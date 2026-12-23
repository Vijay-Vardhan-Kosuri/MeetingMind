import pytest


@pytest.mark.django_db
def test_invite_and_accept_organization_membership(api_client, create_user, org_setup):
    owner, org, _ = org_setup
    invitee = create_user(email="invitee@acme.test")

    api_client.force_authenticate(user=owner)
    inv_resp = api_client.post(
        f"/api/v1/organizations/{org.id}/invite/",
        {"email": invitee.email, "role_slug": "meeting_manager"},
        format="json",
    )
    assert inv_resp.status_code == 201
    token = inv_resp.data["token"]

    api_client.force_authenticate(user=invitee)
    mine = api_client.get("/api/v1/organizations/invitations/mine/")
    assert len(mine.data) == 1

    acc = api_client.post(
        f"/api/v1/organizations/invitations/{token}/respond/",
        {"decision": "accept"},
        format="json",
    )
    assert acc.status_code == 200
    orgs = api_client.get("/api/v1/organizations/")
    assert any(o["id"] == str(org.id) for o in orgs.data["results"])
