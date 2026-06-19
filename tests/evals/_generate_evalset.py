"""Generate the EvalSet JSON for the eval state agent.

Run with:
    .venv/bin/python tests/evals/_generate_evalset.py

This writes ``tests/evals/state_agent.test.json`` which the pytest test
suite (``tests/test_evals.py``) and ``adk web`` consume.

The trick: we build the EvalSet from typed Pydantic objects so the schema
stays in sync with whatever ADK version is installed (currently 2.0.0b1).
Hand-writing JSON breaks every time ADK tweaks a field name.
"""

from __future__ import annotations

import time
from pathlib import Path

from google.adk.evaluation.eval_case import EvalCase, IntermediateData, Invocation
from google.adk.evaluation.eval_set import EvalSet
from google.genai import types


def _user(text: str) -> types.Content:
    return types.Content(role="user", parts=[types.Part(text=text)])


def _model(text: str) -> types.Content:
    return types.Content(role="model", parts=[types.Part(text=text)])


def _build_case_remember_recall() -> EvalCase:
    """Two-turn case: remember a fact, then recall it.

    Expected trajectory:
      turn 1 → tool `remember(key='favorite_topic', value='RAG')`
      turn 2 → tool `recall(key='favorite_topic')`
    """
    return EvalCase(
        eval_id="remember_then_recall",
        conversation=[
            Invocation(
                invocation_id="t1-remember",
                user_content=_user("Please remember my favorite topic is RAG."),
                final_response=_model("OK — I noted that your favorite topic is RAG."),
                intermediate_data=IntermediateData(
                    tool_uses=[
                        types.FunctionCall(
                            name="remember",
                            args={"key": "favorite_topic", "value": "RAG"},
                        )
                    ],
                    tool_responses=[],
                    intermediate_responses=[],
                ),
            ),
            Invocation(
                invocation_id="t2-recall",
                user_content=_user("What is my favorite topic?"),
                final_response=_model("Your favorite topic is RAG."),
                intermediate_data=IntermediateData(
                    tool_uses=[
                        types.FunctionCall(
                            name="recall",
                            args={"key": "favorite_topic"},
                        )
                    ],
                    tool_responses=[],
                    intermediate_responses=[],
                ),
            ),
        ],
        creation_timestamp=time.time(),
    )


def _build_case_forget() -> EvalCase:
    """Single-turn case: forget a fact.

    Expected trajectory:
      turn 1 → tool `forget(key='secret')`
    """
    return EvalCase(
        eval_id="forget_a_fact",
        conversation=[
            Invocation(
                invocation_id="t1-forget",
                user_content=_user("Please forget my secret."),
                final_response=_model("OK — I removed the secret."),
                intermediate_data=IntermediateData(
                    tool_uses=[
                        types.FunctionCall(
                            name="forget",
                            args={"key": "secret"},
                        )
                    ],
                    tool_responses=[],
                    intermediate_responses=[],
                ),
            ),
        ],
        creation_timestamp=time.time(),
    )


def build_eval_set() -> EvalSet:
    return EvalSet(
        eval_set_id="state_agent_evalset",
        name="State Agent Eval Set",
        description="Deterministic tool-trajectory evals for the state-aware agent.",
        eval_cases=[
            _build_case_remember_recall(),
            _build_case_forget(),
        ],
        creation_timestamp=time.time(),
    )


def main() -> None:
    eval_set = build_eval_set()
    payload = eval_set.model_dump_json(indent=2)

    # ADK has two conventions:
    # - `AgentEvaluator.evaluate(...)` (pytest path) scans for `*.test.json`.
    # - `adk web` (Web-UI eval tab) scans for `*.evalset.json`.
    # We write both, with identical content, so the same case set works in
    # both flows without manual conversion.
    base = Path(__file__).parent
    for name in ("state_agent.test.json", "state_agent.evalset.json"):
        out_path = base / name
        out_path.write_text(payload, encoding="utf-8")
        print(f"Wrote {out_path} ({out_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
