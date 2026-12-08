import json
import logging
import random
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

LANGUAGE_PROMPTS = {
    "ru": "на русском языке",
    "en": "in natural, clear English",
    "hy": "գրական հայերեն լեզվով (in natural Armenian, using Armenian script)",
}

TOPIC_ANGLES = [
    "core language semantics and subtle edge cases",
    "memory model, references, or garbage collection / resource management",
    "data structures, time/space complexity, and collection trade-offs",
    "concurrency, asynchronous execution, or thread safety",
    "error handling, exceptions, and defensive coding",
    "debugging a realistic production bug or tricky code behavior",
    "API design, OOP/functional abstractions, and clean architecture",
    "performance optimization, caching, or I/O bottlenecks",
    "testing, mocking, and edge-case verification",
    "standard library internals and ecosystem best practices",
]


class LLMService:
    """Async client for OpenAI-compatible chat completion APIs with safe JSON parsing."""

    async def generate_questions(
        self,
        language: str,
        level: str,
        ui_language: str = "ru",
        avoid_questions: Optional[List[str]] = None,
    ) -> List[str]:
        if not settings.has_llm_key:
            logger.warning("LLM_API_KEY is not configured; using fallback questions.")
            return get_fallback_questions(language, level, ui_language)

        target_lang_instruction = LANGUAGE_PROMPTS.get(ui_language, LANGUAGE_PROMPTS["ru"])
        chosen_angles = random.sample(TOPIC_ANGLES, 5)
        angles_block = "\n".join(f"{i}. {angle}" for i, angle in enumerate(chosen_angles, start=1))

        avoid_block = ""
        if avoid_questions:
            listed = "\n".join(f"- {q}" for q in avoid_questions)
            avoid_block = (
                "\nDo NOT repeat or closely paraphrase any of these recently asked questions:\n"
                f"{listed}\n"
            )

        system_prompt = (
            "You are a strict, experienced technical interviewer who always asks fresh, "
            "practical, non-repetitive questions. Always respond with a strictly valid JSON "
            "object without markdown or extra prose."
        )
        user_prompt = (
            f"Generate exactly 5 distinct technical interview questions.\n"
            f"Programming language: {language}\n"
            f"Candidate level: {level}\n"
            f"Output language for all questions: {target_lang_instruction}\n\n"
            f"Assign each of the 5 questions to one of these focus areas:\n{angles_block}\n"
            f"{avoid_block}\n"
            "Requirements:\n"
            "- Questions must match a real technical interview at this level.\n"
            "- Avoid overused cliché textbook questions when fresher phrasing or scenarios fit.\n"
            f"- Write every question clearly and concisely {target_lang_instruction}.\n"
            '- Return JSON strictly in this format: {"questions": ["Q1", "Q2", "Q3", "Q4", "Q5"]}'
        )

        try:
            payload = await self._call_chat_json(system_prompt, user_prompt, temperature=0.9)
            raw_questions = payload.get("questions")
            validated = self._validate_questions(raw_questions)
            if validated:
                return validated
            logger.warning("LLM returned invalid questions structure: %s", payload)
        except Exception as exc:
            logger.exception("Failed to generate questions via LLM: %s", exc)

        return get_fallback_questions(language, level, ui_language)

    async def evaluate_interview(
        self,
        language: str,
        level: str,
        answers: List[AnswerItem],
        ui_language: str = "ru",
    ) -> FinishInterviewResponse:
        if not settings.has_llm_key:
            logger.warning("LLM_API_KEY is not configured; using fallback evaluation.")
            return build_fallback_evaluation(language, level, answers, ui_language)

        formatted_pairs = []
        for idx, item in enumerate(answers, start=1):
            answer_text = item.answer.strip()
            status = (
                "MISSED / TIME EXPIRED"
                if is_missing_or_timeout(answer_text)
                else "ANSWERED"
            )
            shown_answer = answer_text if answer_text else "[empty]"
            formatted_pairs.append(
                f"Question {idx}: {item.question}\n"
                f"Status: {status}\n"
                f"Candidate answer: {shown_answer}"
            )

        qa_block = "\n\n".join(formatted_pairs)
        target_lang_instruction = LANGUAGE_PROMPTS.get(ui_language, LANGUAGE_PROMPTS["ru"])

        system_prompt = (
            "You are a strict yet constructive technical interviewer and mentor. "
            "Always respond with a strictly valid JSON object without markdown or extra prose."
        )
        user_prompt = (
            f"Evaluate the completed technical interview.\n"
            f"Programming language: {language}\n"
            f"Candidate level: {level}\n"
            f"Output language for feedback: {target_lang_instruction}\n\n"
            f"Candidate responses:\n{qa_block}\n\n"
            "Evaluation rules:\n"
            "- If an answer is empty, cut off, or marked as MISSED / TIME EXPIRED, score that question as 0 and mention it.\n"
            "- Assess technical accuracy, depth, and clarity.\n"
            f"- Write detailed feedback strictly {target_lang_instruction}: strengths, mistakes/inaccuracies, "
            "topics to review, and which answers were missed or incomplete due to the timer.\n"
            '- Return JSON strictly in this format: {"score": 0..100, "feedback": "detailed feedback text"}'
        )

        try:
            payload = await self._call_chat_json(system_prompt, user_prompt, temperature=0.3)
            parsed = self._validate_evaluation(payload)
            if parsed is not None:
                return parsed
            logger.warning("LLM returned invalid evaluation structure: %s", payload)
        except Exception as exc:
            logger.exception("Failed to evaluate answers via LLM: %s", exc)

        return build_fallback_evaluation(language, level, answers, ui_language)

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

            if response.status_code >= 400:
                logger.error(
                    "LLM HTTP %d error body: %s",
                    response.status_code,
                    response.text[:1000],
                )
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
