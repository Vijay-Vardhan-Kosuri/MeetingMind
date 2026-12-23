# Database Schema Overview

MeetingMind uses a normalized relational schema (MySQL 8.0 primary, SQLite3 supported for local development) with UUID primary keys, foreign keys, composite indexes, and soft deletion on core entities.

Core tables:
- `users`, `email_verification_tokens`, `password_reset_tokens`, `user_sessions`, `login_history`
- `rbac_permissions`, `rbac_roles`, `rbac_role_permissions`, `rbac_user_roles`, `rbac_role_assignment_history`
- `organizations`, `organization_memberships`, `invitations`
- `workspaces`, `workspace_memberships`, `workspace_activity_logs`
- `meetings`, `meeting_participants`, `meeting_agendas`, `meeting_attachments`
- `meeting_recordings`, `audio_processing_jobs`
- `transcriptions`, `transcript_segments`, `speakers`
- `summary_versions`, `meeting_decisions`
- `action_items`, `action_item_history`
- `tasks`, `task_assignments`, `task_comments`, `task_attachments`, `task_history`
- `calendar_events`, `notifications`, `notification_preferences`, `notification_delivery_logs`
- `search_history`, `saved_searches`, `export_jobs`, `audit_logs`, `system_configurations`
