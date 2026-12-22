# Stage 1: build the libraries (with hash checking) in a virtual environment
FROM python:3.12-slim@sha256:d348349087e79cfc52b4a3eda389c62ff9cee8f71f01cafb9e0f4e3e7eb70c14 AS builder
WORKDIR /build
COPY requirements.txt .
RUN python -m venv /opt/venv \
    && /opt/venv/bin/pip install --no-cache-dir --require-hashes -r requirements.txt

# Stage 2: small final image, no build tools, non-root user
FROM python:3.12-slim@sha256:d348349087e79cfc52b4a3eda389c62ff9cee8f71f01cafb9e0f4e3e7eb70c14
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
