# Hugging Face Spaces (Docker SDK) expects the app to listen on port 7860 by
# default. We honour that via the A2A_PORT env var so the same image works both
# locally (with --env A2A_PORT=9001) and on HF Spaces.
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    A2A_HOST=0.0.0.0 \
    A2A_PORT=7860

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY agent.py prompt.py server.py ./

EXPOSE 7860

CMD ["python", "server.py"]
