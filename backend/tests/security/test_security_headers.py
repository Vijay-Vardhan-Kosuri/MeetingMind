import pytest


@pytest.mark.django_db
def test_security_headers_present_on_api_responses(auth_client):
    client, _ = auth_client
    resp = client.get("/api/v1/health/")
    assert resp["X-Content-Type-Options"] == "nosniff"
    assert resp["X-Frame-Options"] == "DENY"
