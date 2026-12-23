import logging

from apps.audit.models import AuditLog

logger = logging.getLogger("meetingmind.audit")

SENSITIVE_KEYS = {"password", "token", "secret", "api_key", "mfa_secret", "refresh", "access"}


def _sanitize_metadata(data: dict | None) -> dict:
    if not data:
        return {}
    cleaned = {}
    for k, v in data.items():
        if any(s in str(k).lower() for s in SENSITIVE_KEYS):
            cleaned[k] = "[REDACTED]"
        else:
            cleaned[k] = v
    return cleaned


class AuditService:
    """Centralized helper to write immutable audit records."""

    @classmethod
    def log(
        cls,
        *,
        actor=None,
        action: str,
        resource_type: str,
        resource_id: str = "",
        organization_id=None,
        workspace_id=None,
        ip_address: str | None = None,
        metadata: dict | None = None,
    ) -> AuditLog | None:
        try:
            return AuditLog.objects.create(
                actor=actor if getattr(actor, "is_authenticated", False) else None,
                action=action,
                resource_type=resource_type,
                resource_id=str(resource_id),
                organization_id=organization_id,
                workspace_id=workspace_id,
                ip_address=ip_address,
                metadata=_sanitize_metadata(metadata),
            )
        except Exception as exc:
            logger.warning("Failed to persist audit log for action=%s: %s", action, exc)
            return None
