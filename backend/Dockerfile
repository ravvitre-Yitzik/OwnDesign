# Railway service with root directory /backend.
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_PYTHON_DOWNLOADS=never

WORKDIR /app

# Dependencies come from the lockfile, installed by a pinned uv.
COPY pyproject.toml uv.lock ./
COPY --from=ghcr.io/astral-sh/uv:0.13.6 /uv /usr/local/bin/uv
RUN uv sync --frozen --no-dev --no-cache

COPY scripts/fetch_models.py ./scripts/fetch_models.py
RUN python -m scripts.fetch_models
COPY app ./app
COPY models/yolov8n.onnx ./models/yolov8n.onnx

RUN useradd --system --uid 10001 --no-create-home app
USER app

ENV PATH="/app/.venv/bin:$PATH"

# exec makes uvicorn PID 1, so it receives the platform's stop signal.
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
