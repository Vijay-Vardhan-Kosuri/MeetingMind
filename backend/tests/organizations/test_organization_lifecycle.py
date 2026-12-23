import pytest


@pytest.mark.django_db
def test_create_organization_assigns_admin_role(auth_client):
    client, user = auth_client
    resp = client.post(
        "/api/v1/organizations/",
        {"name": "Beta Labs", "industry": "AI"},
        format="json",
    )
    assert resp.status_code == 201
    org_id = resp.data["id"]
    members = client.get(f"/api/v1/organizations/{org_id}/members/")
    assert members.status_code == 200
    assert len(members.data) == 1
    assert members.data[0]["role_slug"] == "organization_admin"
