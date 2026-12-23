import pytest


@pytest.mark.django_db
def test_analytics_empty_state_returns_zero_metrics(auth_client):
    client, _ = auth_client
    resp = client.get("/api/v1/analytics/overview/")
    assert resp.status_code == 200
    assert resp.data["summary"]["total_meetings"] == 0
    assert resp.data["summary"]["transcription_completion_rate"] == 0.0
