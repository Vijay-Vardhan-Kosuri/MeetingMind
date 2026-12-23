import pytest


@pytest.mark.django_db
def test_system_configuration_requires_super_admin(api_client, create_user):
    regular = create_user(email="reg_cfg@example.com")
    api_client.force_authenticate(user=regular)
    assert api_client.get("/api/v1/system/configurations/").status_code == 403

    super_admin = create_user(email="sa_cfg@example.com", is_superuser=True, is_staff=True)
    api_client.force_authenticate(user=super_admin)
    create = api_client.post(
        "/api/v1/system/configurations/",
        {"key": "MAX_RETENTION", "value": "365", "value_type": "integer"},
        format="json",
    )
    assert create.status_code == 201
