"""Greeting agent – welcomes students and helps them get started.

Also doubles as a small demo for **ADK session state**: the agent has tools
to save (`remember`), load (`recall`), delete (`forget`) and inspect
(`list_state`) values in the session state dict.
"""

from google.adk.agents import LlmAgent
from google.adk.tools import load_memory, preload_memory

from app import config
from app.agent_repo.greeting_agent.memory_tools import memorize_session
from app.agent_repo.greeting_agent.prompt import GREETING_AGENT_INSTRUCTION
from app.agent_repo.greeting_agent.state_tools import (
    forget,
    list_state,
    recall,
    remember,
)


greeting_agent = LlmAgent(
    name="greeting_agent",
    model=config.DEFAULT_LLM_MODEL,
    description="Agent that greets users and answers basic questions about itself.",
    instruction=GREETING_AGENT_INSTRUCTION,
    tools=[
        # Session-state tools
        remember,
        recall,
        forget,
        list_state,
        # Long-term memory bank tools
        memorize_session,  # custom: ingest current session
        load_memory,       # built-in: LLM-driven memory search
        preload_memory,    # built-in: auto-inject relevant memories per turn
    ],
)
