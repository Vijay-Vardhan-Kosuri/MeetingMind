import pytest


@pytest.mark.django_db
def test_workspace_activity_log_endpoint(api_client, org_setup):
    owner, org, _ = org_setup
    api_client.force_authenticate(user=owner)
    ws_resp = api_client.post(
        "/api/v1/workspaces/",
        {"organization": str(org.id), "name": "Product"},
        format="json",
    )
    assert ws_resp.status_code == 201
    act = api_client.get(f"/api/v1/workspaces/{ws_resp.data['id']}/activity/")
    assert act.status_code == 200
    assert act.data[0]["action"] == "workspace.created"
