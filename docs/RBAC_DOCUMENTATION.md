# Role-Based Access Control (RBAC) Documentation

MeetingMind implements database-backed RBAC across 8 system roles:

1. **Super Admin** (`super_admin`): Global authority across all organizations and system configuration.
2. **Organization Admin** (`organization_admin`): Manage organization settings, members, roles, workspaces, and analytics.
3. **Workspace Admin** (`workspace_admin`): Manage assigned workspaces, members, meetings, and tasks.
4. **Meeting Manager** (`meeting_manager`): Create/manage meetings, upload recordings, run AI pipelines, edit summaries, review action items.
5. **Team Lead** (`team_lead`): View team meetings, assign/reassign tasks, monitor deadlines and team analytics.
6. **Member** (`member`): View authorized meetings, upload recordings when permitted, update assigned tasks.
7. **Viewer** (`viewer`): Read-only access to authorized meetings, summaries, and reports.
8. **Auditor** (`auditor`): Read-only access to organization audit logs and compliance reports.

All permissions are enforced on the backend via `RBACService` and DRF permission classes, with versioned cache invalidation on role changes.
