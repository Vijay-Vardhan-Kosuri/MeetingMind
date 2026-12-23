from django.core.cache import cache
from django.db.models import Q

from apps.rbac.models import Permission, Role, RoleAssignmentHistory, RolePermission, UserRole

ALL_PERMISSIONS = [
    ("organization.create", "Create Organization", "organizations"),
    ("organization.view", "View Organization", "organizations"),
    ("organization.manage", "Manage Organization", "organizations"),
    ("workspace.create", "Create Workspace", "workspaces"),
    ("workspace.view", "View Workspace", "workspaces"),
    ("workspace.manage", "Manage Workspace", "workspaces"),
    ("meeting.create", "Create Meeting", "meetings"),
    ("meeting.view", "View Meeting", "meetings"),
    ("meeting.update", "Update Meeting", "meetings"),
    ("meeting.delete", "Delete Meeting", "meetings"),
    ("recording.upload", "Upload Recording", "recordings"),
    ("recording.download", "Download Recording", "recordings"),
    ("recording.delete", "Delete Recording", "recordings"),
    ("transcription.start", "Start Transcription", "transcription"),
    ("transcription.edit", "Edit Transcription", "transcription"),
    ("summary.generate", "Generate Summary", "summarization"),
    ("summary.update", "Update Summary", "summarization"),
    ("action_item.review", "Review Action Items", "action_items"),
    ("task.create", "Create Task", "tasks"),
    ("task.assign", "Assign Task", "tasks"),
    ("task.update", "Update Task", "tasks"),
    ("task.delete", "Delete Task", "tasks"),
    ("analytics.view", "View Analytics", "analytics"),
    ("report.export", "Export Reports", "reports"),
    ("audit.view", "View Audit Logs", "audit"),
    ("user.manage", "Manage Users", "accounts"),
    ("role.manage", "Manage Roles & Permissions", "rbac"),
    ("system.configure", "Configure System", "core"),
]

ROLE_DEFINITIONS = {
    "super_admin": {
        "name": "Super Admin",
        "scope": "global",
        "description": "Highest application-level authority across all organizations and settings.",
        "permissions": [p[0] for p in ALL_PERMISSIONS],
    },
    "organization_admin": {
        "name": "Organization Admin",
        "scope": "organization",
        "description": "Manage organization settings, members, roles, workspaces, and analytics.",
        "permissions": [
            "organization.view",
            "organization.manage",
            "workspace.create",
            "workspace.view",
            "workspace.manage",
            "meeting.create",
            "meeting.view",
            "meeting.update",
            "meeting.delete",
            "recording.upload",
            "recording.download",
            "recording.delete",
            "transcription.start",
            "transcription.edit",
            "summary.generate",
            "summary.update",
            "action_item.review",
            "task.create",
            "task.assign",
            "task.update",
            "task.delete",
            "analytics.view",
            "report.export",
            "role.manage",
            "audit.view",
        ],
    },
    "workspace_admin": {
        "name": "Workspace Admin",
        "scope": "workspace",
        "description": "Manage assigned workspaces, members, meetings, tasks, and analytics.",
        "permissions": [
            "organization.view",
            "workspace.view",
            "workspace.manage",
            "meeting.create",
            "meeting.view",
            "meeting.update",
            "meeting.delete",
            "recording.upload",
            "recording.download",
            "recording.delete",
            "transcription.start",
            "transcription.edit",
            "summary.generate",
            "summary.update",
            "action_item.review",
            "task.create",
            "task.assign",
            "task.update",
            "task.delete",
            "analytics.view",
            "report.export",
        ],
    },
    "meeting_manager": {
        "name": "Meeting Manager",
        "scope": "workspace",
        "description": "Create and manage meetings, recordings, AI processing, summaries, and action items.",
        "permissions": [
            "organization.view",
            "workspace.view",
            "meeting.create",
            "meeting.view",
            "meeting.update",
            "recording.upload",
            "recording.download",
            "transcription.start",
            "transcription.edit",
            "summary.generate",
            "summary.update",
            "action_item.review",
            "task.create",
            "task.assign",
            "task.update",
            "analytics.view",
            "report.export",
        ],
    },
    "team_lead": {
        "name": "Team Lead",
        "scope": "workspace",
        "description": "View team meetings, assign tasks, monitor deadlines, and view team analytics.",
        "permissions": [
            "organization.view",
            "workspace.view",
            "meeting.view",
            "recording.download",
            "task.create",
            "task.assign",
            "task.update",
            "analytics.view",
            "report.export",
        ],
    },
    "member": {
        "name": "Member",
        "scope": "workspace",
        "description": "View authorized meetings, upload recordings when permitted, and update assigned tasks.",
        "permissions": [
            "organization.view",
            "workspace.view",
            "meeting.view",
            "recording.upload",
            "recording.download",
            "task.update",
        ],
    },
    "viewer": {
        "name": "Viewer",
        "scope": "workspace",
        "description": "Read-only access to authorized meetings, summaries, and reports.",
        "permissions": [
            "organization.view",
            "workspace.view",
            "meeting.view",
            "report.export",
        ],
    },
    "auditor": {
        "name": "Auditor",
        "scope": "organization",
        "description": "Read-only access to authorized audit records and compliance reports.",
        "permissions": [
            "organization.view",
            "audit.view",
            "report.export",
            "analytics.view",
        ],
    },
}


class RBACService:
    """Centralized RBAC resolution, assignment, and cache invalidation service."""

    CACHE_TTL = 300

    @classmethod
    def _cache_key(cls, user_id, organization_id=None, workspace_id=None) -> str:
        return f"rbac:perms:{user_id}:{organization_id or 'any'}:{workspace_id or 'any'}"

    @classmethod
    def invalidate_user_cache(cls, user_id) -> None:
        # LocMem/Redis safe: bump a user version key
        version_key = f"rbac:ver:{user_id}"
        try:
            cache.incr(version_key)
        except ValueError:
            cache.set(version_key, 1, timeout=None)

    @classmethod
    def _versioned_key(cls, user_id, organization_id=None, workspace_id=None) -> str:
        ver = cache.get(f"rbac:ver:{user_id}", 0)
        return f"rbac:v{ver}:{user_id}:{organization_id or 'any'}:{workspace_id or 'any'}"

    @classmethod
    def seed_defaults(cls) -> None:
        perm_map = {}
        for code, name, module in ALL_PERMISSIONS:
            perm, _ = Permission.objects.get_or_create(
                code=code,
                defaults={"name": name, "module": module},
            )
            perm_map[code] = perm

        for slug, cfg in ROLE_DEFINITIONS.items():
            role, _ = Role.objects.get_or_create(
                slug=slug,
                organization_id=None,
                defaults={
                    "name": cfg["name"],
                    "scope": cfg["scope"],
                    "description": cfg["description"],
                    "is_system_role": True,
                },
            )
            for perm_code in cfg["permissions"]:
                RolePermission.objects.get_or_create(role=role, permission=perm_map[perm_code])

    @classmethod
    def get_user_role_names(cls, user, organization_id=None, workspace_id=None) -> list[str]:
        if not user or not user.is_authenticated:
            return []
        if user.is_superuser:
            return ["super_admin"]
        qs = UserRole.objects.filter(user=user, is_active=True).select_related("role")
        if organization_id:
            qs = qs.filter(Q(organization_id=organization_id) | Q(organization_id__isnull=True))
        if workspace_id:
            qs = qs.filter(Q(workspace_id=workspace_id) | Q(workspace_id__isnull=True))
        return list(qs.values_list("role__slug", flat=True).distinct())

    @classmethod
    def get_user_permissions(cls, user, organization_id=None, workspace_id=None) -> set[str]:
        if not user or not user.is_authenticated or not user.is_active:
            return set()
        if user.is_superuser:
            return {p[0] for p in ALL_PERMISSIONS}

        key = cls._versioned_key(user.id, organization_id, workspace_id)
        cached = cache.get(key)
        if cached is not None:
            return set(cached)

        qs = UserRole.objects.filter(user=user, is_active=True)
        scope_filter = Q(role__scope="global")
        if organization_id and workspace_id:
            scope_filter |= Q(organization_id=organization_id, workspace_id__isnull=True) | Q(
                workspace_id=workspace_id
            )
        elif organization_id:
            scope_filter |= Q(organization_id=organization_id)
        elif workspace_id:
            scope_filter |= Q(workspace_id=workspace_id)
        else:
            # Any active role grants baseline capability checks when no specific org/ws context is passed
            scope_filter = Q()

        if scope_filter:
            qs = qs.filter(scope_filter)

        role_ids = list(qs.values_list("role_id", flat=True))
        perms = set(
            Permission.objects.filter(roles__id__in=role_ids).values_list("code", flat=True)
        )
        # Every authenticated active user can create an organization unless restricted
        perms.add("organization.create")
        cache.set(key, list(perms), timeout=cls.CACHE_TTL)
        return perms

    @classmethod
    def has_permission(cls, user, permission_code: str, organization_id=None, workspace_id=None) -> bool:
        if not user or not user.is_authenticated or not user.is_active:
            return False
        if user.is_superuser:
            return True
        perms = cls.get_user_permissions(user, organization_id=organization_id, workspace_id=workspace_id)
        return permission_code in perms

    @classmethod
    def assign_role(
        cls,
        user,
        role_slug: str,
        organization_id=None,
        workspace_id=None,
        actor=None,
        reason: str = "",
    ) -> UserRole:
        role = Role.objects.filter(
            Q(slug=role_slug, organization_id=organization_id)
            | Q(slug=role_slug, organization_id__isnull=True)
        ).first()
        if not role:
            raise ValueError(f"Role '{role_slug}' does not exist.")
        user_role, created = UserRole.objects.get_or_create(
            user=user,
            role=role,
            organization_id=organization_id,
            workspace_id=workspace_id,
            defaults={"assigned_by": actor, "is_active": True},
        )
        if not created and not user_role.is_active:
            user_role.is_active = True
            user_role.assigned_by = actor
            user_role.save(update_fields=["is_active", "assigned_by", "updated_at"])

        RoleAssignmentHistory.objects.create(
            user=user,
            role=role,
            action="assigned",
            organization_id=organization_id,
            workspace_id=workspace_id,
            actor=actor,
            reason=reason,
        )
        cls.invalidate_user_cache(user.id)
        return user_role

    @classmethod
    def revoke_role(
        cls,
        user,
        role_slug: str,
        organization_id=None,
        workspace_id=None,
        actor=None,
        reason: str = "",
    ) -> None:
        qs = UserRole.objects.filter(
            user=user,
            role__slug=role_slug,
            organization_id=organization_id,
            workspace_id=workspace_id,
            is_active=True,
        ).select_related("role")
        for ur in qs:
            ur.is_active = False
            ur.save(update_fields=["is_active", "updated_at"])
            RoleAssignmentHistory.objects.create(
                user=user,
                role=ur.role,
                action="revoked",
                organization_id=organization_id,
                workspace_id=workspace_id,
                actor=actor,
                reason=reason,
            )
        cls.invalidate_user_cache(user.id)
