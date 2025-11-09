"""API endpoint tests"""
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_root_endpoint():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "name" in data
    assert "version" in data


def test_health_check():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_get_current_sensors():
    """Test sensor data endpoint"""
    response = client.get("/api/v1/sensors/current")
    assert response.status_code == 200
    data = response.json()
    assert "temperature" in data
    assert "ph" in data
    assert "oxygen" in data
