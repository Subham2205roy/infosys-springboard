"""Tests for application health and root endpoints."""

def test_root_endpoint(client):
    """Verify root endpoint responds with metadata and documentation links."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "documentation" in data
    assert data["documentation"]["swagger_ui"] == "/docs"
    assert data["documentation"]["redoc"] == "/redoc"


def test_health_check_endpoint(client):
    """Verify application health check returns healthy status with PostgreSQL connectivity."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "database" in data
    assert data["database"]["connected"] is True
    assert data["database"]["status"] == "healthy"
    assert "PostgreSQL" in data["database"]["server_version"]


def test_database_health_endpoint(client):
    """Verify database-specific health check endpoint."""
    response = client.get("/api/v1/health/db")
    assert response.status_code == 200
    data = response.json()
    assert data["connected"] is True
    assert data["status"] == "healthy"
    assert data["database"] == "fastapi_db"
    assert data["latency_ms"] >= 0
