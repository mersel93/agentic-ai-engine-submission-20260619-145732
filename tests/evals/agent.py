"""Lightweight, deterministic agent used by the eval test suite.

This is **not** the production registry agent — we want eval runs to be
fully self-contained:
- no peer wiring, no memory bank, no RAG, no MCP, no A2A
- only the state-aware tools (``remember`` / ``recall`` / ``list_state``)
  which behave deterministically and can be evaluated against an expected
  tool trajectory.

ADK's ``AgentEvaluator.evaluate`` looks up ``root_agent`` in the supplied
module — hence the name.
"""

from __future__ import annotations

from google.adk.agents import LlmAgent

from app import config
from app.agent_repo.greeting_agent.state_tools import (
    forget,
    list_state,
    recall,
    remember,
)


root_agent = LlmAgent(
    name="eval_state_agent",
    model=config.DEFAULT_LLM_MODEL,
    description="Deterministic agent for evaluation — exposes session-state tools only.",
    instruction=(
        "You are a stateful note-taking assistant for evaluation runs.\n"
        "RULES:\n"
        "- When the user asks you to remember a fact like 'remember my <key> is <value>' "
        "  or 'merke dir <key> ist <value>': call `remember(key=<key>, value=<value>)`.\n"
        "- When the user asks 'what is my <key>?' / 'was ist mein <key>?': call "
        "  `recall(key=<key>)` and reply with the stored value.\n"
        "- When the user asks you to list everything you know about them: call "
        "  `list_state()`.\n"
        "- When the user asks you to forget something: call `forget(key=<key>)`.\n"
        "- Always use snake_case keys derived from the user's wording "
        "  (e.g. 'favorite color' → 'favorite_color').\n"
        "- After each tool call, briefly confirm the action in one short sentence.\n"
        "- Reply in the SAME language as the user."
    ),
    tools=[remember, recall, forget, list_state],
)
