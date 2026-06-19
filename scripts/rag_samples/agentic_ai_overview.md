# Agentic AI Operations — quick reference

This sample document is shipped with the repo so the **RAG hands-on**
(Lecture 4, slide 112) has something to search over out of the box.
The bootstrap script `scripts/bootstrap_rag_corpus.py` uploads it to GCS
and imports it into the Vertex AI RAG corpus.

## Core concepts

- **AI agent** — autonomous software entity that perceives, reasons,
  plans, acts and (optionally) learns on behalf of a user.
- **Agentic AI system** — a complete system composed of one or more
  agents together with tools, memory, workflows and supporting
  infrastructure.
- **MCP (Model Context Protocol)** — standardised interface that lets an
  agent discover and call tools exposed by a remote MCP server.
- **A2A (Agent-to-Agent)** — protocol for cross-system agent
  communication; lets external agents act as remote sub-agents.

## ADK runtimes

| Runtime | Best for | Customisation | Cost |
|---|---|---|---|
| Vertex AI Agent Engine | Managed, scalable demos | Low | High |
| ADK web server | Interactive UIs, smaller systems | Medium | Medium |
| ADK runner | Fully customised production systems | High | Low (no platform fee) |

## Backend architecture

- REST-based microservices (FastAPI) plus **WebSocket** for token
  streaming, long-running workflows, interactive clarification and
  human-in-the-loop approvals — the recommended default for most
  agentic AI systems.
- Event-driven (Pub/Sub + WebSocket) only for very large-scale or
  background-heavy systems.

## Deployment on Google Cloud

- **Cloud Run** — serverless, scales to zero, simple, stateless,
  per-request CPU billing. Ideal for chat / API workloads.
- **GKE** — full control, supports stateful and GPU/TPU workloads,
  higher operational complexity. Use when Cloud Run limits hurt.

## Observability

- ADK emits OpenTelemetry spans with `gen_ai.*` semantic conventions
  (agent execution, LLM calls, tool calls, token usage, latency).
- On GCP they are exported via `CloudTraceSpanExporter` to Cloud Trace,
  while structlog writes JSON logs to Cloud Logging.

## Evaluation

- **Reference-based** — compare actual answer / trajectory to a known
  good one. Metrics like `tool_trajectory_avg_score` and
  `response_match_score`.
- **Rubric-based** — LLM-as-a-judge against explicit quality criteria
  (conciseness, groundedness, tone, …).
- **EvalSet + EvalCase** — JSON files (`*.evalset.json` for the
  Web UI / `*.test.json` for the AgentEvaluator pytest path) describe
  expected conversations and their tool trajectories.
