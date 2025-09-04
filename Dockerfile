# syntax=docker/dockerfile:1.7

# Build stage (optional for caching dependencies)
FROM python:3.11-slim AS base

# Prevent Python from writing .pyc files and enable unbuffered logs
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Set work directory
WORKDIR /app

# Install system deps (gcc not needed for these wheels typically; add if native deps appear)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency file first to leverage Docker layer caching
COPY requirements.txt ./

# Create venv to keep image clean (optional)
RUN python -m venv /opt/venv \
    && /opt/venv/bin/pip install --no-cache-dir --upgrade pip \
    && /opt/venv/bin/pip install --no-cache-dir -r requirements.txt

# Ensure venv is used
ENV PATH="/opt/venv/bin:$PATH"

# Copy application code
COPY . .

# Create a non-root user
RUN useradd -m appuser
USER appuser

# Expose default port
EXPOSE 8000

# Healthcheck: hit the root endpoint
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD curl --fail http://127.0.0.1:8000/ || exit 1

# Default environment variables (can be overridden at runtime)
ENV DATABASE_URL=postgresql+psycopg2://postgres:postgres@postgres:5432/todo \
    JWT_SECRET=change-me-in-prod \
    JWT_EXPIRE_MINUTES=60

# Run the app with Gunicorn using Uvicorn workers
# Note: Adjust workers according to CPU (2*CPU+1 is common)
CMD ["gunicorn", "-k", "uvicorn.workers.UvicornWorker", "-w", "2", "-b", "0.0.0.0:8000", "main:app"]
