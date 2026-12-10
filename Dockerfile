
FROM python:3.15-slim

WORKDIR /app

# Install uv.
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Configure Python and uv.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PORT=8000

# Copy dependency definitions.
COPY pyproject.toml uv.lock README.md ./

# Copy application source code.
COPY src ./src

# Install production dependencies.
RUN uv sync --frozen --no-dev

# Create a dedicated non-root application user.
RUN addgroup --system app && \
    adduser --system --ingroup app app

# Run the application as the non-root user.
USER app

# Application port.
EXPOSE 8000

# Start FastAPI.
CMD ["sh", "-c", "/app/.venv/bin/uvicorn it_asset_management.main:app --host 0.0.0.0 --port ${PORT:-8000}"]