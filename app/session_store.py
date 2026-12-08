from threading import Lock
from typing import Dict, List, Optional

from app.models import SessionData


class SessionStore:
    """Thread-safe in-memory storage for active interview sessions."""

    def __init__(self, max_sessions: int = 1000) -> None:
        self._sessions: Dict[str, SessionData] = {}
        self._lock = Lock()
        self._max_sessions = max_sessions

    def save(self, session: SessionData) -> None:
        with self._lock:
            if len(self._sessions) >= self._max_sessions:
                oldest_key = next(iter(self._sessions))
                self._sessions.pop(oldest_key, None)
            self._sessions[session.session_id] = session

    def get(self, session_id: str) -> Optional[SessionData]:
        with self._lock:
            return self._sessions.get(session_id)

    def get_recent_questions(
        self,
        language: str,
        level: str,
        ui_language: str,
        limit: int = 15,
    ) -> List[str]:
        """Returns recently asked questions for the same stack/level/locale to avoid repeats."""
        norm_lang = language.strip().lower()
        norm_level = level.strip().lower()
        recent: List[str] = []
        with self._lock:
            for session in reversed(list(self._sessions.values())):
                if (
                    session.language.strip().lower() == norm_lang
                    and session.level.strip().lower() == norm_level
                    and session.ui_language == ui_language
                ):
                    for question in session.questions:
                        if question not in recent:
                            recent.append(question)
                            if len(recent) >= limit:
                                return recent
        return recent


session_store = SessionStore()
