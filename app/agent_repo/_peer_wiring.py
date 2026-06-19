"""Cross-agent peer wiring.

Allows every top-level LlmAgent in the registry to invoke every other agent as a
FunctionTool, and gives them access to the shared Vertex AI Memory Bank via
`load_memory` + `preload_memory`.

This is called once from `agent_registry.py` after all agents are imported.

Notes:
- We use `agent_as_function_tool` (not `sub_agents`/`AgentTool`) to avoid the
  google_search + multiple-tools constraint and the AgentTool nested-dict bug.
- SequentialAgent / RemoteA2aAgent peers are wrapped the same way — they are
  invocable but do not themselves receive peer tools (no LLM/tools surface).
- Each peer call spins up its OWN ADK session inside `agent_as_function_tool`,
  so peer state is not shared. Shared knowledge flows through the Memory Bank
  (same agent_engine_id + user_id) for any peer that has `load_memory`.
"""

from typing import Iterable

from google.adk.agents import LlmAgent
from google.adk.agents.base_agent import BaseAgent
from google.adk.tools import load_memory, preload_memory

from app.agent_repo.research_team._agent_tool_helper import agent_as_function_tool
from app.context.artifacts.artifact_tools import ARTIFACT_TOOL_FUNCTIONS


PEER_DELEGATION_INSTRUCTION = """

PEER AGENT DELEGATION:
You can delegate a sub-task to another specialist agent by calling one of the
`ask_<agent_id>(query: str)` tools below. Use this when the user's request falls
outside your own specialty (for example: a summarizer should call
`ask_research_team` for web research, a greeting agent should call
`ask_summarizer` to summarize a long text, etc.). Pass the user's question
verbatim as `query`, in their language, and return the peer's answer to the
user.

SHARED LONG-TERM MEMORY:
You have access to the shared Vertex AI Memory Bank via `load_memory(query)`.
`preload_memory` already runs automatically each turn. If the user asks about
themselves ("wie heisse ich?", "kennen wir uns?", "do you remember…"), call
`load_memory` with a short relevant query BEFORE answering. Only say you don't
know if the memory search returns nothing useful.

ARTIFACT STORAGE:
You can persist generated content (summaries, reports, notes) as files in
Google Cloud Storage and read them back later in the SAME session:
- `save_artifact_md(filename, content)` — save Markdown / plain text.
- `save_artifact_pdf(filename, content)` — save the same content as a PDF.
- `load_artifact(filename)` — read a previously saved artifact.
- `list_artifacts()` — see what's already stored in this session.
Only save artifacts when the user explicitly asks ("save as PDF", "speichere als
Markdown", "export this") or when producing a long deliverable the user clearly
wants to keep. Always confirm what was saved (filename + version)."""


def _peer_tool_for(agent_id: str, agent: BaseAgent):
    return agent_as_function_tool(
        agent=agent,
        tool_name=f"ask_{agent_id}",
        tool_description=(
            f"Delegate a sub-task to the '{agent_id}' agent. "
            f"Pass the user's question or text verbatim as `query`. "
            f"Returns the peer agent's final answer as a string."
        ),
    )


def wire_peers(registry: dict) -> None:
    """Mutate every LlmAgent in *registry* so it can call every other agent.

    Also appends `load_memory` and `preload_memory` if missing, and extends the
    instruction with a short peer-delegation block.
    """
    # Pre-build one peer FunctionTool per registered agent.
    peer_tools = {
        agent_id: _peer_tool_for(agent_id, meta["agent"])
        for agent_id, meta in registry.items()
    }

    for agent_id, meta in registry.items():
        agent = meta["agent"]
        if not isinstance(agent, LlmAgent):
            # SequentialAgent / RemoteA2aAgent etc. — no tools/instruction surface.
            continue

        existing_tools = list(agent.tools or [])
        existing_names = {
            getattr(t, "name", None) or getattr(getattr(t, "func", None), "__name__", None)
            for t in existing_tools
        }

        # 1) Add peer FunctionTools for every OTHER agent.
        for other_id, tool in peer_tools.items():
            if other_id == agent_id:
                continue
            if f"ask_{other_id}" in existing_names:
                continue
            existing_tools.append(tool)

        # 2) Ensure shared Memory Bank tools are present.
        for mem_tool in (load_memory, preload_memory):
            if mem_tool not in existing_tools:
                existing_tools.append(mem_tool)

        # 3) Ensure shared Artifact tools (MD / PDF / load / list) are present.
        for art_tool in ARTIFACT_TOOL_FUNCTIONS:
            if art_tool not in existing_tools:
                existing_tools.append(art_tool)

        agent.tools = existing_tools

        # 4) Append peer-delegation block to instruction (idempotent).
        if "PEER AGENT DELEGATION:" not in (agent.instruction or ""):
            agent.instruction = (agent.instruction or "") + PEER_DELEGATION_INSTRUCTION
