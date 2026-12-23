import pytest


@pytest.mark.django_db
def test_openapi_schema_endpoint_accessible(api_client):
    resp = api_client.get("/api/v1/schema/")
    assert resp.status_code == 200
