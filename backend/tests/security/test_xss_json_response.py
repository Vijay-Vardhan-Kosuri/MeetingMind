import pytest


@pytest.mark.django_db
def test_xss_payload_stored_and_returned_as_json_not_executed(auth_client):
    client, _ = auth_client
    res = client.post(
        "/api/v1/organizations/",
        {"name": "<script>alert(1)</script>Org"},
        format="json",
    )
    assert res.status_code == 201
    assert res["Content-Type"].startswith("application/json")
