import pytest


@pytest.mark.django_db
def test_sql_injection_payload_in_search_handled_safely(auth_client):
    client, _ = auth_client
    resp = client.get("/api/v1/search/?q=' OR '1'='1'; DROP TABLE users;--")
    assert resp.status_code == 200
    assert resp.data["total_results"] == 0
