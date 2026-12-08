from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import List

from pydantic import BaseModel, Field, field_validator


class StartInterviewRequest(BaseModel):
    """Matches Android StartInterviewRequest: {"language": "...", "level": "..."}."""

    language: str = Field(..., min_length=1, max_length=64)
    level: str = Field(..., min_length=1, max_length=64)

    @field_validator("language", "level")
    @classmethod
    def must_not_be_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field must not be blank")
        return cleaned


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
    """Matches Android FinishInterviewRequest: {"sessionId": "...", "answers": [...]}."""

    sessionId: str = Field(..., min_length=1, max_length=128)
    answers: List[AnswerItem] = Field(..., min_length=1)

    @field_validator("sessionId")
    @classmethod
    def session_id_must_not_be_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("sessionId must not be blank")
        return cleaned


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
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
