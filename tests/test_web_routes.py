"""Web interface route tests"""
import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_dashboard_page():
    """Test dashboard page loads"""
    response = client.get("/")
    assert response.status_code == 200
    assert b"Dashboard" in response.content
    assert b"Sensor Readings" in response.content


def test_equipment_page():
    """Test equipment page loads"""
    response = client.get("/equipment")
    assert response.status_code == 200
    assert b"Equipment Control" in response.content


def test_schedules_page():
    """Test schedules page loads"""
    response = client.get("/schedules")
    assert response.status_code == 200
    assert b"Schedules" in response.content
    assert b"Automate your aquarium" in response.content


def test_alerts_page():
    """Test alerts page loads"""
    response = client.get("/alerts")
    assert response.status_code == 200
    assert b"Alerts" in response.content


def test_settings_page():
    """Test settings page loads"""
    response = client.get("/settings")
    assert response.status_code == 200
    assert b"Settings" in response.content
    assert b"Temperature Unit" in response.content


def test_static_css():
    """Test CSS file is served"""
    response = client.get("/static/css/styles.css")
    assert response.status_code == 200
    assert "text/css" in response.headers["content-type"]


def test_static_js():
    """Test JavaScript file is served"""
    response = client.get("/static/js/app.js")
    assert response.status_code == 200
    assert "javascript" in response.headers["content-type"]


def test_api_root():
    """Test API root endpoint"""
    response = client.get("/api")
    assert response.status_code == 200
    data = response.json()
    assert "name" in data
    assert "version" in data
    assert "status" in data
