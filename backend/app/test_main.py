"""Main app and health endpoint tests."""


def test_root(client):
    """Root endpoint returns API info."""
    resp = client.get("/")
    assert resp.status_code == 200
    data = resp.json()
    assert "message" in data
    # docs may be at root or under links (site router)
    assert "docs" in data or (isinstance(data.get("links"), dict) and "docs" in data["links"])


def test_health(client):
    """Health endpoint returns ok."""
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"
