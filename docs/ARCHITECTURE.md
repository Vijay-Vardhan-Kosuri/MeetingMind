# MeetingMind Architecture

MeetingMind uses a modular, multi-tenant architecture:

- **API Gateway / ASGI**: Django + DRF + Django Channels (`config/asgi.py`) serving REST endpoints under `/api/v1/` and WebSockets under `/ws/`.
- **Tenant Isolation**: Every organization-owned resource (`Workspace`, `Meeting`, `MeetingRecording`, `Task`, `AuditLog`) is scoped to `organization_id` and verified against `OrganizationMembership` and `RBACService`.
- **Async AI Pipeline**: Audio uploads are stored via `RecordingStorageService` and processed asynchronously by Celery (`apps.recordings.tasks.run_meeting_ai_pipeline_task`), emitting real-time progress over Django Channels.
- **Modular AI Adapters**: `apps/integrations/` decouples STT, Diarization, and LLM providers from business logic.
