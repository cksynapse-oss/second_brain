FROM python:3.11-slim

WORKDIR /app

# Install system deps
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Install python deps
COPY pyproject.toml .
RUN pip install --no-cache-dir ".[dev]"

# Copy app code
COPY src/ ./src/
COPY alembic/ ./alembic/
COPY alembic.ini .

ENV PYTHONPATH=/app/src

CMD ["uvicorn", "second_brain.capture.webhook:app", "--host", "0.0.0.0", "--port", "8000"]
