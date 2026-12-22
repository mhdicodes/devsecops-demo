# Stage 1: build the libraries (with hash checking) in a virtual environment
FROM python:3.15-slim@sha256:614f36057c9e5cc2d5e0f537d9e6986170e27bc010d05aefe969ab3e11da9f5f AS builder
WORKDIR /build
COPY requirements.txt .
RUN python -m venv /opt/venv \
    && /opt/venv/bin/pip install --no-cache-dir --require-hashes -r requirements.txt

# Stage 2: small final image, no build tools, non-root user
FROM python:3.15-slim@sha256:614f36057c9e5cc2d5e0f537d9e6986170e27bc010d05aefe969ab3e11da9f5f
# The app does not need setuptools. Remove every copy (fixes CVE-2025-47273)
RUN pip uninstall -y setuptools wheel; find /usr/local -iname 'setuptools*' -prune -exec rm -rf {} +
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    APP_HOST=0.0.0.0 \
    NOTES_DB=/data/notes.db
RUN useradd --system --no-create-home appuser \
    && mkdir /data \
    && chown appuser /data
WORKDIR /app
COPY app.py gunicorn.conf.py ./
USER appuser
EXPOSE 5000
HEALTHCHECK --interval=30s --timeout=3s CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/')"]
CMD ["gunicorn", "-c", "gunicorn.conf.py", "app:app"]
