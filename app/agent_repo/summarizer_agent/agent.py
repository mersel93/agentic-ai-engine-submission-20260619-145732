"""Summarizer agent – summarizes texts and documents provided by the user.

It connects to a local MCP webfetch server (see mcp_servers/webfetch) which exposes a
`fetch_page(url)` tool. The agent can therefore summarize the contents of any URL the
user gives it, in addition to raw pasted text.
"""

import os

from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool import MCPToolset, StreamableHTTPConnectionParams

from app import config
from app.agent_repo.summarizer_agent.prompt import SUMMARIZER_AGENT_INSTRUCTION


_MCP_WEBFETCH_URL = os.getenv("MCP_WEBFETCH_URL", "http://localhost:8765/mcp")


def _make_webfetch_toolset() -> MCPToolset:
    return MCPToolset(
        connection_params=StreamableHTTPConnectionParams(url=_MCP_WEBFETCH_URL),
    )


def build_summarizer_agent(name: str = "summarizer_agent") -> LlmAgent:
    """Factory that builds a fresh summarizer LlmAgent.

    Use this when you need a separate instance (e.g. as a sub_agent in a
    SequentialAgent) because ADK forbids sharing the same agent across parents.
    """
    return LlmAgent(
        name=name,
        model=config.DEFAULT_LLM_MODEL,
        description=(
            "Agent that summarizes texts and documents. Can also fetch a URL via the "
            "MCP webfetch tool and summarize its contents."
        ),
        instruction=SUMMARIZER_AGENT_INSTRUCTION,
        tools=[_make_webfetch_toolset()],
        # Persist each final summary into session.state["last_summary"] so it
        # can be inspected via GET /api/v1/sessions/state and reused by
        # downstream agents (e.g. the summary critic in summarizer_with_critic).
        output_key="last_summary",
    )


# Default singleton instance used by the standalone summarizer entry and as a
# FunctionTool wrapper inside the research_team.
summarizer_agent = build_summarizer_agent()
