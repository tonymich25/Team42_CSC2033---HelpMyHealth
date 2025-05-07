from types import SimpleNamespace
import pytest
from flask import Flask
from app import app
from config import User ,db


def make_request(username: str = "", password: str = "", method: str = "POST"):
    """Helper to create a mock request object for user registration/login."""
    client = app.test_client()
    return SimpleNamespace(client=client, username=username, password=password, method=method)


@pytest.fixture(autouse=True)
def setup_teardown():
    """Setup in-memory test DB and teardown after each test."""
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    with app.app_context():
        db.create_all()
        yield
        db.session.remove()
        db.drop_all()


# Registration Tests
@pytest.mark.parametrize("username,password,expected_status", [
    ("user1", "password1", 200),
    ("testuser", "securepass", 200),
])
def test_register_user_success(username, password, expected_status):
    """Test successful user registrations."""
    req = make_request(username, password)
    res = req.client.post("/register", data={"username": req.username, "password": req.password})
    assert res.status_code == expected_status
    assert b"success" in res.data.lower() or b"registered" in res.data.lower()


@pytest.mark.parametrize("username,password", [
    ("", "pass"),  # Empty username
    ("user", ""),  # Empty password
])
def test_register_missing_fields(username, password):
    """Test registration with missing username or password."""
    req = make_request(username, password)
    res = req.client.post("/register", data={"username": req.username, "password": req.password})
    assert b"required" in res.data.lower() or res.status_code == 400


def test_register_duplicate_user():
    """Test registering a username that already exists."""
    req = make_request("duplicate", "pass123")
    client = req.client
    client.post("/register", data={"username": req.username, "password": req.password})
    res = client.post("/register", data={"username": req.username, "password": req.password})
    assert b"already exists" in res.data.lower() or res.status_code == 409


# Login Tests
def test_login_success():
    """Test successful login with registered user."""
    client = app.test_client()
    client.post("/register", data={"username": "validuser", "password": "validpass"})
    res = client.post("/login", data={"username": "validuser", "password": "validpass"})
    assert b"welcome" in res.data.lower() or res.status_code == 200


def test_login_invalid_password():
    """Test login with wrong password."""
    client = app.test_client()
    client.post("/register", data={"username": "userx", "password": "correct"})
    res = client.post("/login", data={"username": "userx", "password": "wrong"})
    assert b"invalid" in res.data.lower() or res.status_code in [401, 403]


def test_login_nonexistent_user():
    """Test login attempt for a non-existing user."""
    client = app.test_client()
    res = client.post("/login", data={"username": "ghost", "password": "nopass"})
    assert b"not found" in res.data.lower() or res.status_code == 404


# Logout Test
def test_logout():
    """Test logout endpoint after login."""
    client = app.test_client()
    client.post("/register", data={"username": "u", "password": "p"})
    client.post("/login", data={"username": "u", "password": "p"})
    res = client.get("/logout")
    assert b"logged out" in res.data.lower() or res.status_code == 200
