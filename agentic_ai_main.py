"""Application entrypoint – launches the FastAPI server with WebSocket chat."""

import os

import uvicorn

from app.config import configure_logging
from app.telemetry import configure_telemetry
from app.api.fastapi_app import create_app

# Configure structured logging before anything else
configure_logging()
# Register the global OpenTelemetry TracerProvider so ADK auto-exports spans.
configure_telemetry()

# Module-level app instance (used by uvicorn in both local and Cloud Run)
app = create_app()


def main() -> None:
    """Start the uvicorn server for local development."""

    port = int(os.getenv("PORT", "8000"))
    # Reload is great for local dev (auto-pick up code edits) but breaks
    # subprocess-based watchdogs on Cloud Run and pulls in `watchfiles`.
    reload = not os.environ.get("K_SERVICE")
    uvicorn.run(
        "agentic_ai_main:app",
        host="0.0.0.0",
        port=port,
        reload=reload,
        reload_dirs=["app"] if reload else None,
    )


if __name__ == "__main__":
    main()
