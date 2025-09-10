# docker/worker.Dockerfile
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

# Sistem bağımlılıkları: psycopg2 için libpq-dev, Celery health için curl,
# Katana'yı derlemek için git + golang
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libpq-dev curl git golang ca-certificates && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Python bağımlılıkları
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Uygulama kodu
COPY app /app/app

# --- KATANA (go install @latest ile) ---
ENV GO111MODULE=on GOBIN=/usr/local/bin GOPATH=/go
RUN go install github.com/projectdiscovery/katana/cmd/katana@latest
# ---------------------------------------

# Celery worker
CMD ["celery", "-A", "app.tasks.celery_app.celery_app", "worker", "--loglevel=info", "--concurrency=2"]

