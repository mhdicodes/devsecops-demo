FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade setuptools && pip install --no-cache-dir -r requirements.txt

COPY app.py .

# Run as a normal user, not root
RUN useradd --create-home appuser
USER appuser

ENV APP_HOST=0.0.0.0
EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=3s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/')"

CMD ["python", "app.py"]
