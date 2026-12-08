from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator

SUPPORTED_UI_LANGUAGES = {"ru", "en", "hy"}


def normalize_ui_language(value: Optional[str]) -> str:
    """Normalizes UI language tag to one of 'ru', 'en', or 'hy'."""
    if not value:
        return "ru"
    cleaned = value.strip().lower()
    if cleaned in SUPPORTED_UI_LANGUAGES:
        return cleaned
    return "ru"


class StartInterviewRequest(BaseModel):
    """Matches Android StartInterviewRequest: {"language": "...", "level": "...", "uiLanguage": "ru"}."""

    language: str = Field(..., min_length=1, max_length=64)
    level: str = Field(..., min_length=1, max_length=64)
    uiLanguage: str = Field(default="ru", max_length=16)

    @field_validator("language", "level")
    @classmethod
    def must_not_be_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field must not be blank")
        return cleaned

    @field_validator("uiLanguage", mode="before")
    @classmethod
    def clean_ui_language(cls, value: Optional[str]) -> str:
        return normalize_ui_language(value)


class StartInterviewResponse(BaseModel):
    """Matches Android StartInterviewResponse: {"sessionId": "...", "questions": [...]}."""

    sessionId: str
    questions: List[str]


class AnswerItem(BaseModel):
    """Matches Android AnswerItem: {"question": "...", "answer": "..."}."""

    question: str = Field(..., min_length=1)
    answer: str = Field(default="")

    @field_validator("question")
    @classmethod
    def question_must_not_be_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Question must not be blank")
        return cleaned

    @field_validator("answer", mode="before")
    @classmethod
    def normalize_answer(cls, value: object) -> str:
        if value is None:
            return ""
        return str(value)


class FinishInterviewRequest(BaseModel):
    """Matches Android FinishInterviewRequest: {"sessionId": "...", "answers": [...], "uiLanguage": "ru"}."""

    sessionId: str = Field(..., min_length=1, max_length=128)
    answers: List[AnswerItem] = Field(..., min_length=1)
    uiLanguage: Optional[str] = Field(default=None, max_length=16)

    @field_validator("sessionId")
    @classmethod
    def session_id_must_not_be_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("sessionId must not be blank")
        return cleaned

    @field_validator("uiLanguage", mode="before")
    @classmethod
    def clean_optional_ui_language(cls, value: Optional[str]) -> Optional[str]:
        if value is None or not str(value).strip():
            return None
        return normalize_ui_language(str(value))


class FinishInterviewResponse(BaseModel):
    """Matches Android FinishInterviewResponse: {"score": 85, "feedback": "..."}."""

    score: int = Field(..., ge=0, le=100)
    feedback: str


@dataclass
class SessionData:
    """In-memory interview session record."""

    session_id: str
    language: str
    level: str
    questions: List[str]
    ui_language: str = "ru"
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
