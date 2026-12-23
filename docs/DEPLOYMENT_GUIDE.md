# Deployment Guide

1. Copy `.env.example` to `.env` and set strong `SECRET_KEY`, `JWT_SIGNING_KEY`, `DB_PASSWORD`, and AI provider keys.
2. Build and launch all services with Docker Compose:
   ```bash
   docker compose up --build -d
   ```
3. Verify health at `http://localhost:8000/api/v1/health/`.
