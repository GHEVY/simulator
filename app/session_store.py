from threading import Lock
from typing import Dict, Optional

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


session_store = SessionStore()
