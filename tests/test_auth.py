"""Automated tests for HTTP Basic Authentication (run with: pytest -v)."""
import base64
import os
import sys

import pytest

# Make "import app" work when pytest is run from the project folder.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app  # noqa: E402

TEST_USER = "student"
TEST_PASS = "MyStrongPassword123"   # test-only value, not a real credential


def basic(username, password):
    """Build an Authorization header like a browser does."""
    token = base64.b64encode(f"{username}:{password}".encode()).decode()
    return {"Authorization": f"Basic {token}"}


@pytest.fixture
def client(monkeypatch):
    """Test client with the credentials set in the environment."""
    monkeypatch.setenv("APP_USERNAME", TEST_USER)
    monkeypatch.setenv("APP_PASSWORD", TEST_PASS)
    app.config["TESTING"] = True
    return app.test_client()


# 1. Dashboard without credentials
def test_dashboard_without_credentials(client):
    response = client.get("/dashboard")
    assert response.status_code == 401
    assert "Basic" in response.headers["WWW-Authenticate"]


# 2. Dashboard with incorrect credentials
def test_dashboard_with_wrong_password(client):
    response = client.get("/dashboard", headers=basic(TEST_USER, "wrong-password"))
    assert response.status_code == 401
    assert "WWW-Authenticate" in response.headers


def test_dashboard_with_wrong_username(client):
    response = client.get("/dashboard", headers=basic("hacker", TEST_PASS))
    assert response.status_code == 401


# 3. Dashboard with correct credentials
def test_dashboard_with_correct_credentials(client):
    response = client.get("/dashboard", headers=basic(TEST_USER, TEST_PASS))
    assert response.status_code == 200
    assert b"Welcome back" in response.data
    assert TEST_PASS.encode() not in response.data   # password never shown


# 4. Protected projects page
def test_projects_requires_auth(client):
    assert client.get("/projects").status_code == 401
    ok = client.get("/projects", headers=basic(TEST_USER, TEST_PASS))
    assert ok.status_code == 200
    assert b"Website Redesign" in ok.data


# 5. Protected tasks page
def test_tasks_requires_auth(client):
    assert client.get("/tasks").status_code == 401
    ok = client.get("/tasks", headers=basic(TEST_USER, TEST_PASS))
    assert ok.status_code == 200
    assert b"Design homepage mockup" in ok.data


# 6. Missing environment variables
def test_missing_environment_variables(monkeypatch):
    monkeypatch.delenv("APP_USERNAME", raising=False)
    monkeypatch.delenv("APP_PASSWORD", raising=False)
    client = app.test_client()
    # Even "correct-looking" credentials must be refused (fail securely).
    response = client.get("/dashboard", headers=basic(TEST_USER, TEST_PASS))
    assert response.status_code == 500
    assert b"not configured" in response.data


# Public pages must stay open
def test_public_pages_do_not_need_login(client):
    assert client.get("/").status_code == 200
    assert client.get("/security").status_code == 200
