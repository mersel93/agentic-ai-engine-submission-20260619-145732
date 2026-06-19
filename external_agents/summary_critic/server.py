"""Run the summary-critic agent as a stand-alone A2A server.

Locally:
    uvicorn server:app --host 0.0.0.0 --port 9001

In Docker / HF Space the CMD in Dockerfile does the same.

Agent card will be served at:
    http://<host>:<port>/.well-known/agent-card.json
"""

import os

from google.adk.a2a.utils.agent_to_a2a import to_a2a

from agent import summary_critic_agent


HOST = os.getenv("A2A_HOST", "0.0.0.0")
PORT = int(os.getenv("A2A_PORT", "9001"))
# Public URL where the server is reachable (important for the agent card so
# clients know where to send /message/send requests). Defaults to localhost.
PUBLIC_URL = os.getenv("A2A_PUBLIC_URL", f"http://{HOST}:{PORT}")

# `to_a2a` returns a Starlette ASGI app. uvicorn picks it up via `server:app`.
# Parse the public URL so the auto-built agent card advertises the right host.
from urllib.parse import urlparse

_parsed = urlparse(PUBLIC_URL)
_protocol = _parsed.scheme or "http"
_card_host = _parsed.hostname or HOST
_card_port = _parsed.port or PORT

app = to_a2a(
    summary_critic_agent,
    host=_card_host,
    port=_card_port,
    protocol=_protocol,
)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=HOST, port=PORT)
