"""Summarizer-with-critic agent.

A SequentialAgent that first runs the local `summarizer_agent` and then calls an
EXTERNAL agent over the A2A protocol to critique the produced summary.

The external critic lives in `external_agents/summary_critic/` and is exposed as
an A2A server (Docker / Hugging Face Space). We connect to it via ADK's
`RemoteA2aAgent` using its agent-card URL.

If ``SUMMARY_CRITIC_CARD_URL`` is empty (e.g. on Cloud Run without a deployed
critic), we substitute a tiny LlmAgent stub that politely tells the user the
critic isn't reachable — instead of crashing the whole app at import time.
"""

import os

from google.adk.agents import LlmAgent, SequentialAgent
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent

from app import config
from app.agent_repo.summarizer_agent import build_summarizer_agent


# Where the critic's agent card is served.
# Local Docker default: http://localhost:9001/.well-known/agent-card.json
# HF Space:             https://<user>-<space>.hf.space/.well-known/agent-card.json
# Empty string: critic is disabled, a stub agent is used instead.
CRITIC_AGENT_CARD_URL = os.getenv(
    "SUMMARY_CRITIC_CARD_URL",
    "http://localhost:9001/.well-known/agent-card.json",
).strip()


# A fresh summarizer instance for this sequential flow (cannot share the
# standalone `summarizer_agent` because ADK forbids the same agent having two
# parents).
_inner_summarizer = build_summarizer_agent(name="summarizer_inner")


if CRITIC_AGENT_CARD_URL:
    _critic_agent = RemoteA2aAgent(
        name="summary_critic",
        description=(
            "External A2A agent that evaluates the summary produced by the previous "
            "step on faithfulness, completeness, clarity and conciseness."
        ),
        agent_card=CRITIC_AGENT_CARD_URL,
    )
else:
    _critic_agent = LlmAgent(
        name="summary_critic_disabled",
        model=config.DEFAULT_LLM_MODEL,
        description="Stub critic — used when no external A2A critic is configured.",
        instruction=(
            "You are a placeholder for the external A2A summary critic, which "
            "is not configured in this deployment (SUMMARY_CRITIC_CARD_URL is "
            "empty). Respond with exactly one short paragraph telling the user "
            "that the critic step was skipped because no external critic agent "
            "is reachable, and that the summary above is the final result. "
            "Reply in the same language as the user's last message."
        ),
    )


summary_critic_remote = _critic_agent  # backwards-compat alias


summarizer_with_critic_agent = SequentialAgent(
    name="summarizer_with_critic",
    description=(
        "Summarizes the user's text/URL with the local summarizer, then has an "
        "external A2A critic evaluate the result."
    ),
    sub_agents=[_inner_summarizer, _critic_agent],
)
