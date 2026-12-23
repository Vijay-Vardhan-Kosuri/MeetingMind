# Environment Setup

See `.env.example` for all supported environment variables covering:
- Database (`DB_ENGINE=mysql` or `sqlite3`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`)
- Redis & Celery (`REDIS_URL`, `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND`)
- AI Providers (`AI_STT_PROVIDER`, `AI_STT_API_KEY`, `AI_DIARIZATION_PROVIDER`, `AI_LLM_PROVIDER`, `AI_LLM_API_KEY`)
- Security & Retention (`SECRET_KEY`, `JWT_SIGNING_KEY`, `MAX_AUDIO_UPLOAD_MB`, `DATA_RETENTION_DAYS`)
