import pytest

from apps.audit.services import AuditService


@pytest.mark.django_db
def test_audit_log_redacts_secrets_and_is_immutable(api_client, org_setup):
    owner, org, _ = org_setup
    entry = AuditService.log(
        actor=owner,
        action="test.secret_check",
        resource_type="System",
        resource_id="1",
        organization_id=org.id,
        metadata={"api_key": "example-masked-input", "safe": "ok"},
    )
    assert entry.metadata["api_key"] == "[REDACTED]"
    assert entry.metadata["safe"] == "ok"

    api_client.force_authenticate(user=owner)
    del_resp = api_client.delete(f"/api/v1/audit/logs/{entry.id}/")
    assert del_resp.status_code == 405
