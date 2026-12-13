"""ADK session storage.

Sessions hold the model's view of each conversation. They used to live in
memory only, so every restart (or a second server instance) made the assistant
forget the conversation while the UI still showed the old messages.

Now they are stored in a database:
- default: a local SQLite file, data/adk_sessions.db (free, no server needed)
- SESSION_DB_URL: any SQLAlchemy async URL, e.g. a Postgres database
- SESSION_DB_URL=memory: the old in-memory behaviour (useful for tests)
"""
import logging
import os
from pathlib import Path

from google.adk.sessions import BaseSessionService, InMemorySessionService

logger = logging.getLogger(__name__)

_DEFAULT_DB = Path(__file__).resolve().parent.parent / "data" / "adk_sessions.db"


def _build_service() -> BaseSessionService:
    url = os.getenv("SESSION_DB_URL", "").strip()
    if url.lower() == "memory":
        return InMemorySessionService()
    if not url:
        _DEFAULT_DB.parent.mkdir(parents=True, exist_ok=True)
        url = f"sqlite+aiosqlite:///{_DEFAULT_DB}"
    try:
        from google.adk.sessions import DatabaseSessionService
        service = DatabaseSessionService(db_url=url)
        logger.info("ADK sessions stored in database (%s)", url.split("://", 1)[0])
        return service
    except Exception as e:  # missing driver or bad URL: keep the app running
        logger.warning("Could not open session database (%s); falling back to in-memory sessions", e)
        return InMemorySessionService()


class SessionManager:
    """Thin wrapper so the rest of the app gets one shared session service."""

    def __init__(self):
        self.session_service = _build_service()

    def get_service(self) -> BaseSessionService:
        return self.session_service


# Global session manager instance
session_manager = SessionManager()
