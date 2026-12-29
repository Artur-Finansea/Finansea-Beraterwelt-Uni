import sys
from pathlib import Path
from secrets import token_urlsafe

import pytest
from werkzeug.security import generate_password_hash
from sqlalchemy import inspect

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import User, create_app, db


def test_upgrade_from_four_tables_preserves_existing_account():
    legacy = create_app(dict(TESTING=True, SQLALCHEMY_DATABASE_URI="sqlite:///:memory:"))
    old_tables = {"users", "customers", "consultations", "tasks"}
    password = token_urlsafe()
    with legacy.app_context():
        db.metadata.create_all(db.engine, tables=[db.metadata.tables[n] for n in old_tables])
        assert set(inspect(db.engine).get_table_names()) == old_tables
        db.session.add(User(email="Admin@example.com", full_name="Demo", role="admin",
                            password_hash=generate_password_hash(password)))
        db.session.commit()
    for _ in range(2):
        assert legacy.test_cli_runner().invoke(args=["init-db"]).exit_code == 0
    with legacy.app_context():
        assert set(inspect(db.engine).get_table_names()) == old_tables | {
            "login_sessions", "login_failures", "advisor_changes", "first_meetings",
            "advice", "consultation_addenda",
            "insurance_contracts", "insurance_benefits", "insurance_plans", "insurance_versions", "insurance_measures",
            "scenario_revisions", "product_templates", "advice_documents",
        }
    assert login(legacy.test_client(), password=password).status_code == 200


def test_https_cookie(monkeypatch):
    monkeypatch.setenv("COOKIE_SECURE", "true")
    secure = create_app(dict(TESTING=True, SQLALCHEMY_DATABASE_URI="sqlite:///:memory:"))
    response = secure.test_client().get("/api/auth/csrf", base_url="https://example.com")
    assert "Secure" in response.headers["Set-Cookie"]
    assert response.headers["Cache-Control"] == "no-store"


@pytest.fixture
def app():
    app = create_app(dict(TESTING=True, SQLALCHEMY_DATABASE_URI="sqlite:///:memory:",
                          SESSION_COOKIE_SECURE=False))
    app.password = token_urlsafe()
    with app.app_context():
        db.create_all()
        for role in ("admin", "berater"):
            db.session.add(User(email=f"{role}@example.com", full_name=role, role=role,
                                password_hash=generate_password_hash(app.password)))
        db.session.commit()
    return app


def write(client, path, data=None, method="POST"):
    csrf = client.get("/api/auth/csrf").json["csrf"]
    return client.open("/api/" + path, method=method, json=data or {},
                       headers={"X-CSRF-Token": csrf})


def login(client, role="admin", password=None):
    return write(client, "auth/login", dict(email=role + "@example.com",
                                           password=password or client.application.password))


def test_login_logout_and_cookie_replay(app):
    client = app.test_client()
    assert client.get("/api/auth/me").status_code == 401
    assert client.get("/api/users").status_code == 401
    assert write(client, "users").status_code == 401
    response = login(client, "ADMIN")
    assert response.status_code == 200
    assert response.json["user"]["role"] == "admin"
    assert "password" not in response.text
    assert "HttpOnly" in response.headers["Set-Cookie"]
    assert "SameSite=Lax" in response.headers["Set-Cookie"]
    cookie = client.get_cookie("finansea_session")
    assert client.get("/api/auth/me").status_code == 200
    assert write(client, "auth/logout").status_code == 204
    client.set_cookie(cookie.key, cookie.value)
    assert client.get("/api/auth/me").status_code == 401


def test_invalid_unknown_and_throttle(app):
    c = app.test_client()
    wrong = login(c, password=token_urlsafe())
    unknown = login(c, "unknown")
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json == unknown.json
    for _ in range(4):
        assert login(c, password=token_urlsafe()).status_code == 401
    assert login(app.test_client()).status_code == 429


def test_csrf_required_and_rotated(app):
    c = app.test_client()
    assert c.post("/api/auth/login", json={}).status_code == 403
    before = c.get("/api/auth/csrf").json["csrf"]
    assert login(c).json["csrf"] != before
    for path in ("auth/logout", "auth/change-password", "users", "users/2/reset-password"):
        assert c.post("/api/" + path, json={}, headers={"X-CSRF-Token": before}).status_code == 403
    assert c.patch("/api/users/1", json={}).status_code == 403
    assert c.get("/api/auth/me").status_code == 200


def test_advisor_has_no_admin_access(app):
    c = app.test_client()
    assert login(c, "berater").status_code == 200
    assert c.get("/api/auth/me").json["user"]["id"] == 2
    assert c.get("/api/users").status_code == 403
    assert write(c, "users").status_code == 403
    assert write(c, "users/2", {"role": "admin"}, "PATCH").status_code == 403
    assert write(c, "users/1/reset-password").status_code == 403


def test_admin_create_edit_duplicate_validation(app):
    c = app.test_client()
    login(c)
    data = dict(email="New@example.com", full_name="Demo", password=token_urlsafe())
    assert write(c, "users", data).status_code == 201
    assert write(c, "users", {**data, "email": "new@example.com"}).status_code == 409
    assert write(c, "users/3", {"email": "ADMIN@example.com"}, "PATCH").status_code == 409
    for bad in ({"email": "bad"}, {"role": "root"}, {"full_name": " "}, {"is_active": 1},
                {"password_hash": "bad"}, {"email": []}):
        assert write(c, "users/3", bad, "PATCH").status_code == 400
    assert write(c, "users/3", {"role": "admin"}, "PATCH").json["user"]["role"] == "admin"
    result = c.get("/api/users")
    assert len(result.json["users"]) == 3 and "password" not in result.text
    assert write(c, "users/3", method="DELETE").status_code == 405


def test_deactivate_reactivate_reset_and_role_change(app):
    admin, other = app.test_client(), app.test_client()
    login(admin)
    login(other, "berater")
    assert write(admin, "users/2", {"is_active": False}, "PATCH").status_code == 200
    assert login(app.test_client(), "berater").status_code == 401
    assert write(admin, "users/2", {"is_active": True}, "PATCH").status_code == 200
    assert other.get("/api/auth/me").status_code == 401
    assert login(other, "berater").status_code == 200
    new = token_urlsafe()
    assert write(admin, "users/2/reset-password", {"new_password": new}).status_code == 204
    assert other.get("/api/auth/me").status_code == 401
    assert login(other, "berater").status_code == 401
    assert login(other, "berater", new).status_code == 200
    assert write(admin, "users/2", {"role": "admin"}, "PATCH").status_code == 200
    assert other.get("/api/auth/me").status_code == 401


def test_password_change_ends_all_sessions(app):
    a, b = app.test_client(), app.test_client()
    for c in (a, b):
        login(c, "berater")
    data = dict(current_password=token_urlsafe(), new_password=token_urlsafe())
    assert write(a, "auth/change-password", data).status_code == 400
    data["current_password"] = app.password
    assert write(a, "auth/change-password", data).status_code == 204
    for c in (a, b):
        assert c.get("/api/auth/me").status_code == 401
    assert login(a, "berater", data["new_password"]).status_code == 200


def test_last_active_admin(app):
    c = app.test_client()
    login(c)
    for data in ({"is_active": False}, {"role": "berater"}):
        assert write(c, "users/1", data, "PATCH").status_code == 409
    assert c.get("/api/users").status_code == 200


def test_demo_command_preserves_accounts(app):
    runner = app.test_cli_runner()
    new = token_urlsafe()
    assert runner.invoke(args=["demo-users"], input=(new + "\n") * 4).exit_code == 0
    assert runner.invoke(args=["demo-users"]).exit_code == 0
    assert login(app.test_client()).status_code == 200
    for alias in ("artur", "marius"):
        assert login(app.test_client(), alias, new).json["user"]["role"] == "berater"
