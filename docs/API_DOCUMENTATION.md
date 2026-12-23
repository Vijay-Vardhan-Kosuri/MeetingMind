# MeetingMind API Documentation

Interactive OpenAPI/Swagger documentation is served at:
- Swagger UI: `/api/v1/docs/`
- ReDoc: `/api/v1/redoc/`
- OpenAPI Schema: `/api/v1/schema/`

## Primary Endpoint Groups

- `/api/v1/auth/` — Registration, JWT login/refresh/logout, MFA, sessions, login history, profile.
- `/api/v1/rbac/` — Roles, permissions, user-role assignments, assignment history.
- `/api/v1/organizations/` — Organizations, members, invitations.
- `/api/v1/workspaces/` — Workspaces, members, activity logs.
- `/api/v1/meetings/` — Meetings, participants, agendas, attachments.
- `/api/v1/recordings/` — Single & chunked audio uploads, streaming, AI pipeline trigger.
- `/api/v1/transcriptions/` — Versioned transcripts, editing, export.
- `/api/v1/diarization/` — Speakers, participant mapping, timeline.
- `/api/v1/summaries/` — AI summaries, decisions, regeneration, editing.
- `/api/v1/action-items/` — Extraction, human review, approval & task conversion.
- `/api/v1/tasks/` — Task CRUD, assignment, comments, attachments, history.
- `/api/v1/calendar/` — Unified schedule feed & rescheduling.
- `/api/v1/search/` — Global knowledge search, history, saved searches.
- `/api/v1/analytics/overview/` — Live database metrics & trends.
- `/api/v1/notifications/` — In-app alerts, read state, preferences.
- `/api/v1/reports/` — PDF, DOCX, TXT, CSV export jobs & downloads.
- `/api/v1/audit/logs/` — Immutable audit trail.
- `/api/v1/integrations/status/` — AI provider configuration diagnostics.
