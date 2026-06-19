"""Make tests/evals importable as a Python package.

ADK's ``AgentEvaluator.evaluate`` imports ``<agent_module>`` and then looks
for a submodule called ``agent`` on it (or accepts a module path ending in
``.agent``). We re-export the ``agent`` submodule here so the package itself
works as ``agent_module`` for the evaluator.
"""

from . import agent  # noqa: F401  (re-exported for AgentEvaluator)
