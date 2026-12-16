# Brain Connectivity Analysis — Multi-stage Dockerfile
# Build: docker build -t brain-connectivity .
# Run:   docker run --rm brain-connectivity --help

# ─── Builder stage ───────────────────────────────────────────────────────────
FROM python:3.11-slim AS builder

# Install system deps for building wheels (if any)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    libopenblas-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python deps to /install
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ─── Runtime stage ────────────────────────────────────────────────────────────
FROM python:3.11-slim AS runtime

# Install runtime system deps (minimal)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libopenblas0 \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy installed packages from builder
COPY --from=builder /install /usr/local

# Copy source code
COPY . .

# Create data directories (for DVC/volume mounts)
RUN mkdir -p /data/raw /data/processed /results /data/labels \
    && chown -R 1000:1000 /app /data /results

# Non-root user for security
RUN useradd -m -u 1000 brain && chown -R brain:brain /app /data /results
USER brain

# Environment
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    CONFIG_PATH=/app/config.yaml \
    PATH="/home/brain/.local/bin:${PATH}"

# Healthcheck
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD python -c "import brain_connectivity; print('OK')" || exit 1

# Entry point
ENTRYPOINT ["python", "-m", "brain_connectivity"]
CMD ["--help"]