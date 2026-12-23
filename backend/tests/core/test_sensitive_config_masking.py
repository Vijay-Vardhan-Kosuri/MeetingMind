import pytest

from apps.core.models import SystemConfiguration


@pytest.mark.django_db
def test_sensitive_system_configuration_is_masked(api_client, create_user):
    sa = create_user(email="sa_mask@example.com", is_superuser=True, is_staff=True)
    SystemConfiguration.objects.create(
        key="PROVIDER_SECRET", value="super-secret-value", is_sensitive=True
    )
    api_client.force_authenticate(user=sa)
    resp = api_client.get("/api/v1/system/configurations/")
    assert resp.status_code == 200
    assert resp.data["results"][0]["value"] == "********"
