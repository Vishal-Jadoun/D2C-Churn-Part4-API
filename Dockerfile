# ============================================================================
# Vishal-Jadoun | Part 4 — Dockerfile
# D2C Customer Churn Intelligence & Retention Project
# ============================================================================

# Use official, lightweight python base image
FROM python:3.10-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONIOENCODING=utf-8 \
    PORT=8000

# Set working directory inside container
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy and install dependencies first (to leverage Docker build caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy model artifact and application code
COPY model.pkl .
COPY app/ ./app/

# Expose API port
EXPOSE 8000

# Command to run uvicorn server at startup
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT}"]
