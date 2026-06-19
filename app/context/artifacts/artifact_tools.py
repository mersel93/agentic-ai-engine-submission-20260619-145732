"""Artifact tools the agents can call.

Wraps ``tool_context.save_artifact / load_artifact / list_artifacts`` for two
common content types we want to expose to the LLM:

- Markdown (text) — saved as a UTF-8 text Part with mime ``text/markdown``.
- PDF (binary) — generated on the fly from text/markdown content via fpdf2.

Filenames default to ``<basename>.md`` / ``<basename>.pdf``. The underlying
``GcsArtifactService`` is configured by the runner (see
``app/handlers/agent_team_handler.py``), so artifacts persist to GCS.
"""

from __future__ import annotations

from typing import Any

from fpdf import FPDF
from google.adk.tools import ToolContext
from google.genai import types


def _ensure_extension(filename: str, ext: str) -> str:
    return filename if filename.lower().endswith(ext) else f"{filename}{ext}"


async def save_artifact_md(
    filename: str,
    content: str,
    tool_context: ToolContext,
) -> dict[str, Any]:
    """Save *content* as a Markdown artifact under *filename*.

    Args:
        filename: Target filename. ``.md`` is appended if missing.
        content: Markdown text to store.

    Returns:
        Status dict with the saved filename and version number.
    """
    name = _ensure_extension(filename, ".md")
    part = types.Part.from_bytes(
        data=content.encode("utf-8"),
        mime_type="text/markdown",
    )
    version = await tool_context.save_artifact(filename=name, artifact=part)
    return {"status": "ok", "filename": name, "version": version}


async def save_artifact_pdf(
    filename: str,
    content: str,
    tool_context: ToolContext,
) -> dict[str, Any]:
    """Generate a PDF from *content* and save it as an artifact.

    Uses fpdf2 with a simple A4 layout. Each line of *content* becomes one
    PDF line; long lines wrap automatically via ``multi_cell``.

    Args:
        filename: Target filename. ``.pdf`` is appended if missing.
        content: Plain text or Markdown to render into the PDF.

    Returns:
        Status dict with the saved filename and version number.
    """
    name = _ensure_extension(filename, ".pdf")

    pdf = FPDF(format="A4", unit="mm")
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", size=11)
    # Strip characters fpdf2's core fonts can't render (latin-1 only).
    safe = content.encode("latin-1", errors="replace").decode("latin-1")
    pdf.multi_cell(0, 6, safe)
    data = bytes(pdf.output())

    part = types.Part.from_bytes(data=data, mime_type="application/pdf")
    version = await tool_context.save_artifact(filename=name, artifact=part)
    return {"status": "ok", "filename": name, "version": version}


async def load_artifact(
    filename: str,
    tool_context: ToolContext,
) -> dict[str, Any]:
    """Load the latest version of an artifact and return its content.

    Text-like artifacts (markdown, plain text, json) are returned as a string
    in ``content``. Binary artifacts return a short summary instead of the
    raw bytes (we don't want to dump PDF bytes into the LLM context).

    Args:
        filename: Exact artifact filename to load.

    Returns:
        Status dict with content (text) or a binary summary.
    """
    part = await tool_context.load_artifact(filename=filename)
    if part is None:
        return {"status": "not_found", "filename": filename}

    if part.text:
        return {"status": "ok", "filename": filename, "mime": "text/plain", "content": part.text}

    if part.inline_data:
        mime = part.inline_data.mime_type or "application/octet-stream"
        data = part.inline_data.data or b""
        if mime.startswith("text/") or mime in ("application/json", "application/xml"):
            return {
                "status": "ok",
                "filename": filename,
                "mime": mime,
                "content": data.decode("utf-8", errors="replace"),
            }
        return {
            "status": "ok",
            "filename": filename,
            "mime": mime,
            "size_bytes": len(data),
            "note": "Binary artifact — use the UI to download.",
        }

    return {"status": "empty", "filename": filename}


async def list_artifacts(tool_context: ToolContext) -> dict[str, Any]:
    """List filenames of all artifacts in the current session."""
    names = await tool_context.list_artifacts()
    return {"status": "ok", "count": len(names), "filenames": list(names)}


ARTIFACT_TOOL_FUNCTIONS = (
    save_artifact_md,
    save_artifact_pdf,
    load_artifact,
    list_artifacts,
)
