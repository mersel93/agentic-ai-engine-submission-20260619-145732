"""Helper to wrap an LlmAgent as a clean FunctionTool with a single `query: str` arg.

Background:
  ADK's built-in AgentTool sometimes confuses Gemini, which then passes nested dicts
  like {'request': {'request': '...'}} into the tool call. That leads to:
    "1 validation error for Part text Input should be a valid string"
  Wrapping the agent in a FunctionTool with an explicit `query: str` parameter
  gives the LLM an unambiguous signature and avoids the issue.
"""

from typing import Callable

from google.adk.agents import BaseAgent
from google.adk.runners import Runner
from google.adk.sessions.in_memory_session_service import InMemorySessionService
from google.adk.tools import FunctionTool
from google.genai import types


def agent_as_function_tool(
    agent: BaseAgent,
    tool_name: str,
    tool_description: str,
) -> FunctionTool:
    """Return a FunctionTool(query: str) -> str that runs *agent* on the query."""

    async def _call(query: str) -> str:
        session_service = InMemorySessionService()
        session = await session_service.create_session(
            app_name=agent.name, user_id="tool_user"
        )
        runner = Runner(
            agent=agent,
            app_name=agent.name,
            session_service=session_service,
        )
        content = types.Content(
            role="user",
            parts=[types.Part.from_text(text=query)],
        )
        chunks: list[str] = []
        async for event in runner.run_async(
            user_id="tool_user",
            session_id=session.id,
            new_message=content,
        ):
            if event.content and event.content.parts:
                for p in event.content.parts:
                    if p.text and not getattr(p, "thought", False):
                        chunks.append(p.text)
        return "\n".join(chunks) if chunks else ""

    _call.__name__ = tool_name
    _call.__doc__ = tool_description
    return FunctionTool(_call)
