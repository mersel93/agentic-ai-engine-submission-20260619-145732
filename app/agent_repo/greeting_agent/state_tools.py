"""State-aware tools for the greeting agent.

These tools demonstrate how to **save and load variables in the ADK session
state** from within an LlmAgent. Each tool receives a ``ToolContext`` injected
by the runner; ``tool_context.state`` is a dict-like proxy whose mutations are
persisted as state-delta events on the session.

Key naming conventions used by ADK:
- ``"foo"``        -> session-scoped (lost when session is reset)
- ``"user:foo"``   -> user-scoped (shared across all sessions of the same user)
- ``"app:foo"``    -> app-scoped (shared across all users of this app)
- ``"temp:foo"``   -> transient (not persisted)

For the lecture demo we use plain session-scoped keys.
"""

from typing import Any

from google.adk.tools import ToolContext


def remember(key: str, value: str, tool_context: ToolContext) -> dict[str, Any]:
    """Save a value under ``key`` into the current session state.

    Args:
        key: The state key (e.g. ``"favorite_topic"``).
        value: The value to store as a string.

    Returns:
        A status dict confirming what was stored.
    """
    tool_context.state[key] = value
    return {"status": "saved", "key": key, "value": value}


def recall(key: str, tool_context: ToolContext) -> dict[str, Any]:
    """Load the value stored under ``key`` from the session state.

    Args:
        key: The state key to look up.

    Returns:
        A status dict with ``found=True`` and the value, or ``found=False``
        if the key is not in state.
    """
    if key in tool_context.state:
        return {"status": "ok", "found": True, "key": key, "value": tool_context.state[key]}
    return {"status": "ok", "found": False, "key": key, "value": None}


def forget(key: str, tool_context: ToolContext) -> dict[str, Any]:
    """Remove the value stored under ``key`` from the session state.

    Args:
        key: The state key to delete.

    Returns:
        A status dict indicating whether the key existed before deletion.
    """
    existed = key in tool_context.state
    if existed:
        del tool_context.state[key]
    return {"status": "ok", "deleted": existed, "key": key}


def list_state(tool_context: ToolContext) -> dict[str, Any]:
    """List all keys currently in the session state.

    Returns:
        A dict with the list of keys and their value previews (truncated to
        80 chars each for safety in the chat output).
    """
    items = []
    for key in tool_context.state.to_dict().keys():
        value = tool_context.state[key]
        preview = str(value)
        if len(preview) > 80:
            preview = preview[:77] + "..."
        items.append({"key": key, "preview": preview})
    return {"status": "ok", "count": len(items), "items": items}
