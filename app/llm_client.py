import json
import logging
import re
from typing import Any, Dict, List, Optional

import httpx

from app.config import settings
from app.fallback import (
    build_fallback_evaluation,
    get_fallback_questions,
    is_missing_or_timeout,
)
from app.models import AnswerItem, FinishInterviewResponse

logger = logging.getLogger("interview_server.llm")

CODE_FENCE_RE = re.compile(r"^```(?:json)?\s*|\s*```$", re.IGNORECASE | re.MULTILINE)


class LLMService:
    """Async client for OpenAI-compatible chat completion APIs with safe JSON parsing."""

    async def generate_questions(self, language: str, level: str) -> List[str]:
        if not settings.has_llm_key:
            logger.warning("LLM_API_KEY is not configured; using fallback questions.")
            return get_fallback_questions(language, level)

        system_prompt = (
            "Ты строгий, опытный технический интервьюер. "
            "Отвечай строго валидным JSON-объектом без пояснений и markdown."
        )
        user_prompt = (
            f"Сгенерируй ровно 5 разных технических вопросов для собеседования.\n"
            f"Язык программирования: {language}\n"
            f"Уровень кандидата: {level}\n\n"
            "Требования:\n"
            "- Вопросы должны соответствовать реальному техническому интервью этого уровня.\n"
            "- Формулируй вопросы чётко и лаконично на русском языке.\n"
            '- Верни JSON строго вида: {"questions": ["Вопрос 1", "Вопрос 2", "Вопрос 3", "Вопрос 4", "Вопрос 5"]}'
        )

        try:
            payload = await self._call_chat_json(system_prompt, user_prompt, temperature=0.7)
            raw_questions = payload.get("questions")
            validated = self._validate_questions(raw_questions)
            if validated:
                return validated
            logger.warning("LLM returned invalid questions structure: %s", payload)
        except Exception as exc:
            logger.exception("Failed to generate questions via LLM: %s", exc)

        return get_fallback_questions(language, level)

    async def evaluate_interview(
        self,
        language: str,
        level: str,
        answers: List[AnswerItem],
    ) -> FinishInterviewResponse:
        if not settings.has_llm_key:
            logger.warning("LLM_API_KEY is not configured; using fallback evaluation.")
            return build_fallback_evaluation(language, level, answers)

        formatted_pairs = []
        for idx, item in enumerate(answers, start=1):
            answer_text = item.answer.strip()
            status = (
                "ПРОПУЩЕН / ВРЕМЯ ВЫШЛО"
                if is_missing_or_timeout(answer_text)
                else "ОТВЕТ ДАН"
            )
            shown_answer = answer_text if answer_text else "[пусто]"
            formatted_pairs.append(
                f"Вопрос {idx}: {item.question}\n"
                f"Статус: {status}\n"
                f"Ответ кандидата: {shown_answer}"
            )

        qa_block = "\n\n".join(formatted_pairs)
        system_prompt = (
            "Ты строгий, но конструктивный технический интервьюер и ментор. "
            "Отвечай строго валидным JSON-объектом без markdown и лишнего текста."
        )
        user_prompt = (
            f"Оцени прохождение технического собеседования.\n"
            f"Язык программирования: {language}\n"
            f"Уровень кандидата: {level}\n\n"
            f"Ответы кандидата:\n{qa_block}\n\n"
            "Правила оценки:\n"
            "- Если ответ пустой, оборванный или помечен как истёкшее время — ставь за него 0 баллов и отметь это.\n"
            "- Учитывай техническую точность, глубину и ясность формулировок.\n"
            "- Напиши развёрнутый feedback на русском языке: сильные стороны, ошибки/неточности, "
            "что стоит повторить и какие вопросы были пропущены или неполны из-за таймера.\n"
            '- Верни JSON строго вида: {"score": 0..100, "feedback": "подробный текст на русском"}'
        )

        try:
            payload = await self._call_chat_json(system_prompt, user_prompt, temperature=0.3)
            parsed = self._validate_evaluation(payload)
            if parsed is not None:
                return parsed
            logger.warning("LLM returned invalid evaluation structure: %s", payload)
        except Exception as exc:
            logger.exception("Failed to evaluate answers via LLM: %s", exc)

        return build_fallback_evaluation(language, level, answers)

    async def _call_chat_json(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float,
    ) -> Dict[str, Any]:
        url = f"{settings.llm_base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {settings.llm_api_key}",
            "Content-Type": "application/json",
        }
        body: Dict[str, Any] = {
            "model": settings.llm_model,
            "temperature": temperature,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }

        async with httpx.AsyncClient(timeout=settings.llm_timeout_seconds) as client:
            response = await client.post(url, headers=headers, json=body)
            # Some OpenAI-compatible providers reject response_format; retry once without it.
            if response.status_code == 400 and "response_format" in body:
                body.pop("response_format", None)
                response = await client.post(url, headers=headers, json=body)

            response.raise_for_status()
            data = response.json()

        content = data["choices"][0]["message"]["content"]
        return self._parse_json_object(content)

    @staticmethod
    def _parse_json_object(raw_text: str) -> Dict[str, Any]:
        cleaned = CODE_FENCE_RE.sub("", raw_text.strip()).strip()
        try:
            parsed = json.loads(cleaned)
        except json.JSONDecodeError:
            start = cleaned.find("{")
            end = cleaned.rfind("}")
            if start == -1 or end == -1 or end <= start:
                raise
            parsed = json.loads(cleaned[start : end + 1])

        if not isinstance(parsed, dict):
            raise ValueError("Expected JSON object from LLM")
        return parsed

    @staticmethod
    def _validate_questions(raw_questions: Any) -> Optional[List[str]]:
        if not isinstance(raw_questions, list):
            return None
        cleaned = [str(q).strip() for q in raw_questions if str(q).strip()]
        if len(cleaned) < 3:
            return None
        return cleaned[:5]

    @staticmethod
    def _validate_evaluation(payload: Dict[str, Any]) -> Optional[FinishInterviewResponse]:
        raw_score = payload.get("score")
        raw_feedback = payload.get("feedback")

        if raw_score is None or raw_feedback is None:
            return None

        try:
            score_int = int(round(float(raw_score)))
        except (TypeError, ValueError):
            return None

        score_clamped = max(0, min(100, score_int))
        feedback_text = str(raw_feedback).strip()
        if not feedback_text:
            return None

        return FinishInterviewResponse(score=score_clamped, feedback=feedback_text)


llm_service = LLMService()
