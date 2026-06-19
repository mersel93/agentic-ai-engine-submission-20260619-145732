"""The actual critic LlmAgent. Re-used by `server.py` to wire up A2A."""

import os

from google.adk.agents import LlmAgent

from prompt import SUMMARY_CRITIC_INSTRUCTION


MODEL = os.getenv("CRITIC_MODEL", "gemini-2.5-flash")


summary_critic_agent = LlmAgent(
    name="summary_critic",
    model=MODEL,
    description=(
        "Evaluates the quality of a text summary on faithfulness, completeness, "
        "clarity and conciseness. Returns scores plus actionable feedback."
    ),
    instruction=SUMMARY_CRITIC_INSTRUCTION,
)
