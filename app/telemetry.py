"""OpenTelemetry tracing setup.

Registers a global ``TracerProvider`` so that ADK (and any other OTel-aware
library in the process) automatically exports spans for:

- agent execution traces
- LLM calls (with ``gen_ai.*`` semantic-convention attributes)
- tool calls and agent handovers
- prompts / model responses / token usage

Exporters:
- **Cloud Run** (``IS_CLOUD_RUN=True``) → Google Cloud Trace via
  ``CloudTraceSpanExporter``.
- **Local dev** → ``ConsoleSpanExporter`` so you see traces in your terminal.

Call ``configure_telemetry()`` once at process start, right after
``configure_logging()``.
"""

from __future__ import annotations

import structlog

from opentelemetry import trace
from opentelemetry.sdk.resources import SERVICE_NAME, SERVICE_VERSION, Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    BatchSpanProcessor,
    ConsoleSpanExporter,
)

from app import config

logger = structlog.get_logger(__name__)

_configured = False


def configure_telemetry(service_name: str = "agentic-ai-engine") -> None:
    """Register the global TracerProvider exactly once.

    Calling this more than once is a no-op so reload-aware setups (uvicorn
    --reload) don't stack exporters.
    """
    global _configured
    if _configured:
        return

    resource = Resource.create(
        {
            SERVICE_NAME: service_name,
            SERVICE_VERSION: "0.1.0",
            "deployment.environment": "cloud_run" if config.IS_CLOUD_RUN else "local",
        }
    )
    provider = TracerProvider(resource=resource)

    if config.IS_CLOUD_RUN:
        # Lazy import: only pulled when we actually export to GCP.
        from opentelemetry.exporter.cloud_trace import CloudTraceSpanExporter

        exporter = CloudTraceSpanExporter(project_id=config.GOOGLE_CLOUD_PROJECT)
        provider.add_span_processor(BatchSpanProcessor(exporter))
        logger.info(
            "OpenTelemetry → Google Cloud Trace",
            project=config.GOOGLE_CLOUD_PROJECT,
            service=service_name,
        )
    else:
        provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))
        logger.info(
            "OpenTelemetry → Console exporter (local dev)",
            service=service_name,
        )

    trace.set_tracer_provider(provider)
    _configured = True
