"""RAG retrieval tool factory.

Builds a ``VertexAiRagRetrieval`` tool bound to the application's RAG corpus
(see ``rag_engine_handler``).

Startup behaviour is deliberately lazy:
- If the env var ``RAG_CORPUS`` is set, we register the tool immediately using
  that resource name — no Vertex AI calls at import time.
- Otherwise the tool is NOT registered at startup (so app boot stays fast
  and works offline). To enable RAG, set ``RAG_CORPUS`` in ``.env`` or
  trigger ``rag_engine_handler.corpus_name`` once (e.g. via the
  ``/api/v1/rag/files`` endpoint) and restart the app.
"""

from __future__ import annotations

import structlog

from google.adk.tools.retrieval import VertexAiRagRetrieval

from app import config

logger = structlog.get_logger(__name__)

_cached_tool: VertexAiRagRetrieval | None = None


def get_rag_retrieval_tool() -> VertexAiRagRetrieval | None:
    """Return a singleton ``VertexAiRagRetrieval`` tool for the app corpus.

    Returns ``None`` if ``RAG_CORPUS`` is not configured, so callers can skip
    registration without crashing the app on startup.
    """
    global _cached_tool
    if _cached_tool is not None:
        return _cached_tool

    corpus_name = config.RAG_CORPUS
    if not corpus_name:
        logger.info(
            "RAG_CORPUS not set – skipping RAG tool registration "
            "(set RAG_CORPUS in .env to enable)"
        )
        return None

    _cached_tool = VertexAiRagRetrieval(
        name="rag_retrieval",
        description=(
            "Retrieve passages from the application's curated knowledge base "
            "(Vertex AI RAG corpus). Use this when the user asks about topics "
            "covered by uploaded documents (lecture material, internal docs, "
            "course notes, …). Returns the most relevant chunks plus their "
            "source. Prefer this over web search for in-corpus knowledge."
        ),
        rag_corpora=[corpus_name],
        similarity_top_k=5,
        vector_distance_threshold=0.6,
    )
    logger.info("RAG retrieval tool registered", corpus=corpus_name)
    return _cached_tool
