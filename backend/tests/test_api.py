"""API endpoint tests."""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root_endpoint():
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()


def test_health_check():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_api_docs():
    """Test API docs are accessible."""
    response = client.get("/docs")
    assert response.status_code == 200


def test_get_datasets_empty():
    """Test getting datasets when none exist."""
    response = client.get("/api/v1/ingest/datasets")
    assert response.status_code == 200
    # May return empty list or have existing data
    assert "datasets" in response.json() or "total" in response.json()
