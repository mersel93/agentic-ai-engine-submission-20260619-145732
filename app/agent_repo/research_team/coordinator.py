"""Research team coordinator – routes requests to specialists.

We expose the specialists as FunctionTools (each with a clean `query: str` signature)
instead of using AgentTool / sub_agents:
  - sub_agents would make ADK inject `transfer_to_agent` into the search_agent,
    which conflicts with google_search ("Multiple tools are supported only when they
    are all search tools.").
  - AgentTool sometimes triggers a Gemini quirk where the LLM passes nested dicts
    into the tool's `request` arg, breaking Part validation.
FunctionTool with an explicit single string parameter avoids both issues.
"""

from google.adk.agents import LlmAgent

from app import config
from app.agent_repo.research_team._agent_tool_helper import agent_as_function_tool
from app.agent_repo.research_team.prompts import COORDINATOR_INSTRUCTION
from app.agent_repo.research_team.search_agent import search_agent
from app.agent_repo.summarizer_agent import summarizer_agent
from app.context.rag.rag_tools import get_rag_retrieval_tool


search_web_tool = agent_as_function_tool(
    agent=search_agent,
    tool_name="search_web",
    tool_description=(
        "Search the web with Google for information about a topic, question, or URL. "
        "Pass the user's question or topic verbatim as `query`. "
        "Returns gathered findings with source URLs."
    ),
)

summarize_text_tool = agent_as_function_tool(
    agent=summarizer_agent,
    tool_name="summarize_text",
    tool_description=(
        "Summarize a piece of text into TL;DR, key points, and takeaways. "
        "Pass the full text to summarize as `query`. Returns the structured summary."
    ),
)


_team_tools = [search_web_tool, summarize_text_tool]

# Add the RAG retrieval tool if a corpus is available. Lazy so app startup
# never fails when Vertex AI RAG is not configured (e.g. CI / first run).
_rag_tool = get_rag_retrieval_tool()
if _rag_tool is not None:
    _team_tools.append(_rag_tool)


research_team_agent = LlmAgent(
    name="research_team_coordinator",
    model=config.DEFAULT_LLM_MODEL,
    description="Coordinator that routes user requests to a search specialist and the summarizer.",
    instruction=COORDINATOR_INSTRUCTION,
    tools=_team_tools,
)
