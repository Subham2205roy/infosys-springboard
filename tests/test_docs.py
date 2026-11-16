"""Tests for Swagger UI, ReDoc, and OpenAPI documentation endpoints."""

def test_openapi_json(client):
    """Verify OpenAPI JSON schema generation and metadata."""
    response = client.get("/openapi.json")
    assert response.status_code == 200
    data = response.json()
    assert "openapi" in data
    assert "info" in data
    assert data["info"]["title"] == "Infosys Springboard FastAPI Backend"
    assert "paths" in data
    assert "/api/v1/health" in data["paths"]
    assert "/api/v1/health/db" in data["paths"]
    assert "/api/v1/items" in data["paths"]


def test_swagger_ui_html(client):
    """Verify Swagger UI HTML is served at /docs."""
    response = client.get("/docs")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "swagger-ui" in response.text.lower()


def test_redoc_html(client):
    """Verify ReDoc documentation HTML is served at /redoc."""
    response = client.get("/redoc")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "redoc" in response.text.lower()
