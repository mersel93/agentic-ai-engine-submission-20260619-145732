"""FastMCP server exposing a single tool: fetch_page(url).

Run locally (HTTP transport, streamable-http):
    python -m mcp_servers.webfetch.server
        or
    python mcp_servers/webfetch/server.py

The server listens on http://0.0.0.0:8765/mcp (configurable via env vars).
"""

from __future__ import annotations

import logging
import os

import httpx
from mcp.server.fastmcp import FastMCP

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("mcp.webfetch")

HOST = os.getenv("MCP_HOST", "0.0.0.0")
PORT = int(os.getenv("MCP_PORT", "8765"))
DEFAULT_TIMEOUT = float(os.getenv("MCP_FETCH_TIMEOUT", "20"))
MAX_BYTES = int(os.getenv("MCP_MAX_BYTES", str(2 * 1024 * 1024)))  # 2 MB cap

mcp = FastMCP("webfetch", host=HOST, port=PORT)


@mcp.tool()
def fetch_page(url: str) -> str:
    """Fetch a web page over HTTP(S) and return its raw response body as text.

    Use this to retrieve the contents of a public URL (HTML, JSON, plain text, …).
    The response is capped to ~2 MB to keep things manageable for the LLM.

    Args:
        url: The full URL to fetch, including scheme (http:// or https://).

    Returns:
        The textual content of the response. On error, a short message starting
        with "ERROR:" is returned (never raises) so the calling agent can react.
    """
    if not url or not isinstance(url, str):
        return "ERROR: 'url' must be a non-empty string."
    if not (url.startswith("http://") or url.startswith("https://")):
        return "ERROR: 'url' must start with http:// or https://."

    logger.info("Fetching %s", url)
    try:
        with httpx.Client(
            follow_redirects=True,
            timeout=DEFAULT_TIMEOUT,
            headers={
                "User-Agent": (
                    "agentic-ai-engine-mcp-webfetch/0.1 "
                    "(+https://github.com/google/adk-python)"
                )
            },
        ) as client:
            response = client.get(url)
        response.raise_for_status()
    except httpx.HTTPStatusError as exc:
        return f"ERROR: HTTP {exc.response.status_code} from {url}"
    except httpx.RequestError as exc:
        return f"ERROR: request failed for {url}: {exc!s}"
    except Exception as exc:  # noqa: BLE001
        return f"ERROR: unexpected error fetching {url}: {exc!s}"

    body = response.text
    if len(body.encode("utf-8", errors="ignore")) > MAX_BYTES:
        logger.info("Truncating response from %s (over %d bytes)", url, MAX_BYTES)
        body = body[: MAX_BYTES // 2] + "\n...[truncated]..."
    return body


if __name__ == "__main__":
    logger.info("Starting MCP webfetch server on http://%s:%d/mcp", HOST, PORT)
    mcp.run(transport="streamable-http")
