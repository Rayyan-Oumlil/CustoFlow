"""ADK sessions survive a restart when stored in the session database."""
import asyncio
import importlib


def test_sessions_persist_across_restart(tmp_path, monkeypatch):
    db = tmp_path / "sessions.db"
    monkeypatch.setenv("SESSION_DB_URL", f"sqlite+aiosqlite:///{db}")
    import memory.session_store as store

    async def run():
        first = store._build_service()
        await first.create_session(app_name="CustoFlow", user_id="u1", session_id="s1")
        restarted = store._build_service()  # a new process would build a new service
        return await restarted.get_session(app_name="CustoFlow", user_id="u1", session_id="s1")

    assert asyncio.run(run()) is not None


def test_memory_option_keeps_old_behaviour(monkeypatch):
    monkeypatch.setenv("SESSION_DB_URL", "memory")
    import memory.session_store as store
    from google.adk.sessions import InMemorySessionService
    assert isinstance(store._build_service(), InMemorySessionService)
