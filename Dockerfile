FROM python:3.11-slim

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
ENV HISTORY_FILE=/app/data/decisions_history.json

# Install uv (single static binary install path handled by pip)
RUN pip install --no-cache-dir uv

# Copy pyproject first for layer caching and install runtime deps only
COPY pyproject.toml ./
RUN uv pip install --system --no-cache .

# Copy the rest (app code, data, templates, tests not required at runtime)
COPY . .

# Create directory for data persistence
RUN mkdir -p /app/data

EXPOSE 8000
CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
