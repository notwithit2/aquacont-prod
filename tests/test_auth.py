"""Authentication tests"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from app.core.models import Base
from app.core.database import get_db

# Test database setup
engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
Base.metadata.create_all(bind=engine)

client = TestClient(app)


def test_register_user():
    """Test user registration"""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "testpass123"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "testuser"
    assert data["email"] == "test@example.com"
    assert "id" in data


def test_register_duplicate_username():
    """Test registering with duplicate username"""
    # First registration
    client.post(
        "/api/v1/auth/register",
        json={
            "username": "duplicate",
            "email": "user1@example.com",
            "password": "pass123"
        }
    )
    
    # Try duplicate
    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "duplicate",
            "email": "user2@example.com",
            "password": "pass123"
        }
    )
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"]


def test_login():
    """Test user login"""
    # Register user
    client.post(
        "/api/v1/auth/register",
        json={
            "username": "loginuser",
            "email": "login@example.com",
            "password": "loginpass123"
        }
    )
    
    # Login
    response = client.post(
        "/api/v1/auth/token",
        data={
            "username": "loginuser",
            "password": "loginpass123"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password():
    """Test login with wrong password"""
    # Register user
    client.post(
        "/api/v1/auth/register",
        json={
            "username": "wrongpass",
            "email": "wrong@example.com",
            "password": "correctpass"
        }
    )
    
    # Try wrong password
    response = client.post(
        "/api/v1/auth/token",
        data={
            "username": "wrongpass",
            "password": "wrongpassword"
        }
    )
    assert response.status_code == 401


def test_get_current_user():
    """Test getting current user info"""
    # Register and login
    client.post(
        "/api/v1/auth/register",
        json={
            "username": "currentuser",
            "email": "current@example.com",
            "password": "pass123"
        }
    )
    
    login_response = client.post(
        "/api/v1/auth/token",
        data={
            "username": "currentuser",
            "password": "pass123"
        }
    )
    token = login_response.json()["access_token"]
    
    # Get current user
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "currentuser"


def test_get_current_user_no_token():
    """Test getting current user without token"""
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401


def test_change_password():
    """Test changing password"""
    # Register and login
    client.post(
        "/api/v1/auth/register",
        json={
            "username": "changepass",
            "email": "change@example.com",
            "password": "oldpass123"
        }
    )
    
    login_response = client.post(
        "/api/v1/auth/token",
        data={
            "username": "changepass",
            "password": "oldpass123"
        }
    )
    token = login_response.json()["access_token"]
    
    # Change password
    response = client.put(
        "/api/v1/auth/me/password",
        params={
            "current_password": "oldpass123",
            "new_password": "newpass123"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    
    # Try login with new password
    response = client.post(
        "/api/v1/auth/token",
        data={
            "username": "changepass",
            "password": "newpass123"
        }
    )
    assert response.status_code == 200
