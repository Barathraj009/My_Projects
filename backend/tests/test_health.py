def test_health_endpoint_responds(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert "status" in data
    assert "model_available" in data
    assert "database_available" in data
    assert data["database_available"] is True
