import pytest


@pytest.mark.django_db
def test_search_history_and_saved_searches(auth_client):
    client, _ = auth_client
    client.get("/api/v1/search/?q=roadmap")
    hist = client.get("/api/v1/search/history/")
    assert hist.status_code == 200
    assert hist.data[0]["query"] == "roadmap"

    saved = client.post("/api/v1/search/saved/", {"name": "Roadmap", "query": "roadmap"}, format="json")
    assert saved.status_code == 201
