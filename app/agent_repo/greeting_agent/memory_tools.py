"""Memory-bank tools for the greeting agent.

Demonstrates how an agent can interact with the configured ADK
``MemoryService`` (here: ``VertexAiMemoryBankService``):

- ``memorize_session``: ingest the *current* session into the memory bank
  so its content becomes available as long-term memories in future sessions.
- For *reading* memories we use the ADK built-in tools ``load_memory``
  (LLM-driven search) and ``preload_memory`` (auto-injected at turn start);
  see ``agent.py``.

All access goes through ``tool_context`` which exposes the
runner-configured memory service directly.
"""

from typing import Any

from google.adk.tools import ToolContext


async def memorize_session(tool_context: ToolContext) -> dict[str, Any]:
    """Persist the current session into the long-term memory bank.

    Call this when the user explicitly asks to "save", "memorize" or
    "remember this conversation", or at the end of a meaningful exchange
    that should be recallable in future sessions.

    Returns:
        A status dict. ``status="ok"`` on success, ``status="unavailable"``
        if no memory service is configured on the runner.
    """
    try:
        await tool_context.add_session_to_memory()
    except Exception as exc:  # noqa: BLE001 – surface error to the LLM
        return {"status": "error", "error": str(exc)}
    return {
        "status": "ok",
        "message": "Current session ingested into the memory bank.",
        "session_id": tool_context.session.id,
    }
