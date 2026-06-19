---
title: Summary Critic A2A
emoji: 🧐
colorFrom: indigo
colorTo: purple
sdk: docker
app_port: 7860
pinned: false
---

# Summary Critic (A2A Agent)

External agent that evaluates summaries produced by another agent. Exposed via
the open **Agent-to-Agent (A2A)** protocol so it can be plugged into any A2A
compatible client (here: the `agentic-ai-engine` ADK app via
`google.adk.agents.RemoteA2aAgent`).

## Endpoints

- Agent card: `GET /.well-known/agent-card.json`
- JSON-RPC: `POST /` (methods `message/send`, `message/stream`, …)

## Environment

| Variable           | Default                   | Purpose                                  |
|--------------------|---------------------------|------------------------------------------|
| `A2A_HOST`         | `0.0.0.0`                 | Bind address                             |
| `A2A_PORT`         | `7860`                    | Bind port (HF default)                   |
| `A2A_PUBLIC_URL`   | `http://0.0.0.0:7860`     | Public base URL advertised in the card   |
| `CRITIC_MODEL`     | `gemini-2.5-flash`        | LLM used by the critic                   |
| `GOOGLE_API_KEY`   | —                         | If not using Vertex AI                   |
| `GOOGLE_GENAI_USE_VERTEXAI` | —                | Set `true` to switch to Vertex backend   |

On Hugging Face: add `GOOGLE_API_KEY` (and optionally `A2A_PUBLIC_URL` set to
`https://<user>-<space>.hf.space`) as Space secrets.

## Local run

```bash
docker build -t summary-critic .
docker run --rm -p 9001:7860 \
  -e GOOGLE_API_KEY=$GOOGLE_API_KEY \
  -e A2A_PUBLIC_URL=http://localhost:9001 \
  summary-critic
```

Then:

```bash
curl http://localhost:9001/.well-known/agent-card.json
```
