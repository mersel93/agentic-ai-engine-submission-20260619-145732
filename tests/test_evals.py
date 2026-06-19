"""Pytest wrapper around ADK's ``AgentEvaluator``.

Runs the EvalSets under ``tests/evals/`` against the deterministic
``tests/evals/agent.root_agent``.

Skipped when no Google credentials are available, so the suite stays green
on developer machines without GCP access.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from google.adk.evaluation import AgentEvaluator


EVAL_DIR = Path(__file__).parent / "evals"


def _has_google_credentials() -> bool:
    """Eval needs real Gemini calls — require ADC or an API key."""
    if os.getenv("GOOGLE_API_KEY"):
        return True
    cred_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    if cred_path and Path(cred_path).expanduser().is_file():
        return True
    # Default ADC location on Linux/macOS
    adc = Path.home() / ".config" / "gcloud" / "application_default_credentials.json"
    return adc.is_file()


pytestmark = pytest.mark.skipif(
    not _has_google_credentials(),
    reason="No Google credentials available — skipping live eval.",
)


@pytest.mark.asyncio
async def test_state_agent_trajectory() -> None:
    """The eval state agent must follow the expected tool trajectory."""
    await AgentEvaluator.evaluate(
        agent_module="tests.evals",
        eval_dataset_file_path_or_dir=str(EVAL_DIR / "state_agent.test.json"),
        num_runs=1,  # keep cost / latency low in CI
        print_detailed_results=True,
    )
