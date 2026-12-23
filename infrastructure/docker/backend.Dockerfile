FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    default-libmysqlclient-dev \
    pkg-config \
    ffmpeg \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements/base.txt /app/requirements/base.txt
COPY backend/requirements/prod.txt /app/requirements/prod.txt
RUN pip install --upgrade pip && pip install -r /app/requirements/prod.txt

COPY backend /app

RUN mkdir -p /app/media /app/staticfiles /app/logs

EXPOSE 8000

CMD ["daphne", "-b", "0.0.0.0", "-p", "8000", "config.asgi:application"]
