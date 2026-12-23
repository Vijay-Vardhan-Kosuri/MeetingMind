# MeetingMind — AI-Powered Meeting Management & Productivity Platform

MeetingMind is a full-stack, production-oriented web application that converts meeting recordings into searchable timestamped transcripts, performs speaker diarization, generates structured AI summaries, extracts verified action items, and tracks team tasks and deadlines with enterprise-grade 8-role RBAC.

## Key Features

- **Authentication & Security**: JWT access/refresh tokens with rotation & blacklisting, email verification, password reset, TOTP MFA, active session management, and login history.
- **Organizations & Workspaces**: Multi-tenant organization isolation, private/organization workspaces, email invitations with expiration, and member directory.
- **Meeting Lifecycle**: Scheduling, agendas, participants, attachments, status tracking, search & filters, and soft-delete retention.
- **Audio Upload & Processing**: Single and chunked uploads (MP3, WAV, M4A, AAC, FLAC, OGG), metadata extraction, HTTP Range streaming, and asynchronous Celery/Redis AI pipelines.
- **AI Transcription & Speaker Diarization**: Configurable STT (`openai_whisper`, `deepgram`, `faster_whisper`), versioned transcript editing, speaker mapping, and participation timelines.
- **AI Summarization & Action Items**: Executive/detailed summaries, decisions, human-in-the-loop action item review before task assignment, and conversion to tracked tasks.
- **Tasks, Calendar, Search & Analytics**: Personal/team task dashboards, unified calendar feed, global knowledge search across transcripts, real-time Recharts analytics, PDF/DOCX/TXT/CSV exports, and immutable audit logs.
- **8-Role RBAC**: Super Admin, Organization Admin, Workspace Admin, Meeting Manager, Team Lead, Member, Viewer, and Auditor.

## Technology Stack

- **Frontend**: React 18, TypeScript, Vite, Tailwind CSS, React Router, TanStack Query, Zustand, React Hook Form, Zod, Recharts.
- **Backend**: Python, Django 5.1, Django REST Framework, Django Channels (WebSockets), Celery, SimpleJWT, drf-spectacular (OpenAPI).
- **Databases & Storage**: MySQL 8.0 (with SQLite3 local dev support), Redis 7, Local / S3-compatible object storage.
- **Infrastructure**: Docker, Docker Compose, GitHub Actions CI/CD, Pytest, Vitest, Playwright, Ruff, ESLint.

## Prerequisites

- Python 3.12+
- Node.js 20+ and npm
- MySQL 8.0+ (or SQLite3 for quick local development)
- Redis 7+ (for Celery background tasks and WebSockets)
- Docker & Docker Compose (optional, for containerized deployment)

## Local Development Setup

### 1. Environment Configuration

```bash
cp .env.example .env
```

### 2. Backend Setup

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements/dev.txt
python manage.py migrate
python manage.py seed_rbac
python manage.py seed_data   # Optional: loads sample orgs, workspaces, meetings, transcripts, summaries, tasks & all 8 RBAC role accounts (password: MeetingMind123!)
python manage.py createsuperuser
python manage.py runserver 0.0.0.0:8000
```

### 3. Celery Worker & Beat (Optional for background AI jobs)

```bash
cd backend
celery -A config worker -l info
celery -A config beat -l info
```

### 4. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser. API documentation is available at `http://localhost:8000/api/v1/docs/`.

## Docker Deployment

```bash
docker compose up --build -d
```

## Running Tests

```bash
# Backend tests
cd backend && pytest

# Frontend unit & component tests
cd frontend && npm run test

# Frontend E2E tests
cd frontend && npm run test:e2e
```
