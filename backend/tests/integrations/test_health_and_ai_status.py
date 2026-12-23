import pytest


@pytest.mark.django_db
def test_health_check_and_ai_provider_status(auth_client):
    client, _ = auth_client
    health = client.get("/api/v1/health/")
    assert health.status_code == 200
    assert health.data["status"] == "healthy"

    ai = client.get("/api/v1/integrations/status/")
    assert ai.status_code == 200
    assert "stt" in ai.data
    assert "diarization" in ai.data
    assert "llm" in ai.data
