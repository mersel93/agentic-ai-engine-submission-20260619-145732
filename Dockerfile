# Dockerfile for the main FastAPI app (agentic_ai_main.py)
#
# Uses uv + uv.lock so the container gets the exact same dependency versions
# as your local .venv (in particular google-adk 2.0.0b1, which provides
# MCPToolset). Plain `pip install .` would resolve to a different version
# and break the summarizer agent.
FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/usr/local \
    PORT=8000

WORKDIR /app

# Install uv.
RUN pip install --upgrade pip && pip install uv

# Install deps from the lockfile first for better layer caching.
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project --no-dev

# Then copy the source and install the project itself.
COPY app ./app
COPY agentic_ai_main.py ./
RUN uv sync --frozen --no-dev

EXPOSE 8000

CMD ["python", "agentic_ai_main.py"]
