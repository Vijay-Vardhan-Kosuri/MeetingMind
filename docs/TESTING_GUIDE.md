# Testing Guide

- **Backend**: `cd backend && pytest --cov=apps`
- **Frontend Unit/Component**: `cd frontend && npm run test`
- **End-to-End (Playwright)**: `cd frontend && npm run test:e2e`

External AI providers (Whisper, Deepgram, OpenAI, Anthropic) are mocked in deterministic unit tests while real provider adapters are verified against configuration diagnostics.
