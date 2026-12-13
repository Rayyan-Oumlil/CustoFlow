"""Per-request context for agent tools.

Tools used to find "the current session" by taking the most recent entry in a
module-level dict, so two customers chatting at the same time could see each
other's orders and tickets. ContextVars are scoped to the asyncio task that
handles one /chat request (and are copied into threads it starts), so each
request only ever sees its own values.
"""
from contextvars import ContextVar
from typing import Optional, Dict

_session_id: ContextVar[Optional[str]] = ContextVar("cf_session_id", default=None)
_user_id: ContextVar[Optional[str]] = ContextVar("cf_user_id", default=None)
_customer_id: ContextVar[Optional[str]] = ContextVar("cf_customer_id", default=None)


def set_request_context(session_id: Optional[str], user_id: Optional[str], customer_id: Optional[str]) -> None:
    _session_id.set(session_id)
    _user_id.set(user_id)
    _customer_id.set(customer_id.lower() if customer_id else None)


def get_request_context() -> Dict[str, Optional[str]]:
    return {"session_id": _session_id.get(), "user_id": _user_id.get(), "customer_id": _customer_id.get()}


def clear_request_context() -> None:
    set_request_context(None, None, None)
