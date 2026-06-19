"""Agent registry – maps agent_id to LlmAgent instances and display metadata.

To add a new agent:
  1. Create a new sub-package under agent_repo/
  2. Import the agent here
  3. Add an entry to AGENT_REGISTRY
"""

from google.adk.agents import LlmAgent
from google.adk.tools import AgentTool

from app.agent_repo.greeting_agent import greeting_agent
from app.agent_repo.summarizer_agent import summarizer_agent
from app.agent_repo.summarizer_with_critic import summarizer_with_critic_agent
from app.agent_repo.research_team import research_team_agent
from app.agent_repo._peer_wiring import wire_peers

"""
from app.context.artifacts.artifact_tools import save_artifact, load_artifact, list_artifacts

try:
    from google.adk.tools import preload_memory, load_memory
    _MEMORY_TOOLS = {preload_memory, load_memory}
except ImportError:
    _MEMORY_TOOLS = set()

_ARTIFACT_FUNCTIONS = {save_artifact, load_artifact, list_artifacts}
"""

AGENT_REGISTRY: dict[str, dict] = {
    "greeting_agent": {
        "agent": greeting_agent,
        "label": "Welcome",
        "description": "Welcomes students and helps them get started.",
        "icon": "👋",
    },
    "summarizer_agent": {
        "agent": summarizer_agent,
        "label": "Summarizer",
        "description": "Summarizes texts and documents into TL;DR, key points, and takeaways.",
        "icon": "📝",
    },
    "summarizer_with_critic": {
        "agent": summarizer_with_critic_agent,
        "label": "Summarizer + Critic (A2A)",
        "description": "Summarizes the input, then an external A2A critic evaluates the summary.",
        "icon": "🧐",
    },
    "research_team": {
        "agent": research_team_agent,
        "label": "Research Team",
        "description": "Coordinator team: routes to a search specialist and the summarizer.",
        "icon": "🔍",
    },
}


# Wire every LlmAgent so it can call every other agent as a FunctionTool and
# has shared access to the Vertex AI Memory Bank (load_memory / preload_memory).
wire_peers(AGENT_REGISTRY)


def get_agent(agent_id: str) -> LlmAgent:
    """Look up an agent by ID. Raises KeyError if not found."""
    entry = AGENT_REGISTRY[agent_id]
    return entry["agent"]


def list_agents() -> list[dict]:
    """Return metadata for all registered agents (for the UI)."""
    return [
        {
            "id": agent_id,
            "label": meta["label"],
            "description": meta["description"],
            "icon": meta["icon"],
            #"has_artifacts": has_artifact_tools(meta["agent"]),
            #"has_memory": has_memory_tools(meta["agent"]),
            #"has_rag": has_rag_tools(meta["agent"]),
        }
        for agent_id, meta in AGENT_REGISTRY.items()
    ]

# def has_artifact_tools(agent: LlmAgent) -> bool:
#     """Check whether *agent* has any of the artifact tool functions."""
#     for tool in agent.tools or []:
#         func = getattr(tool, "func", tool)
#         if func in _ARTIFACT_FUNCTIONS:
#             return True
#     return False
#
#
# def has_memory_tools(agent: LlmAgent) -> bool:
#     """Check whether *agent* has any memory tools (preload or load)."""
#     for tool in agent.tools or []:
#         if tool in _MEMORY_TOOLS:
#             return True
#     return False
#
#
# def has_rag_tools(agent: LlmAgent) -> bool:
#     """Check whether *agent* has a RAG retrieval AgentTool."""
#     for tool in agent.tools or []:
#         if isinstance(tool, AgentTool) and getattr(tool, "name", "") == "rag_retrieval_agent":
#             return True
#     return False
