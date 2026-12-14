from secrets import token_urlsafe

import pytest
from werkzeug.security import generate_password_hash

from test_auth import login, write
from app import User, create_app, db


def configure(monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "true")
    monkeypatch.setenv("APP_ENV", "local-demo")
    monkeypatch.setenv("DATABASE_URL", "sqlite:////app/instance/demo.db")
    monkeypatch.delenv("FLASK_ENV", raising=False)


def memory_app():
    return create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"})


@pytest.fixture
def demo(monkeypatch):
    configure(monkeypatch)
    app = memory_app()
    result = app.test_cli_runner().invoke(args=["init-db"])
    assert result.exit_code == 0, result.exception
    return app


def test_default_has_no_demo_routes(monkeypatch):
    monkeypatch.delenv("DEMO_MODE", raising=False)
    app = memory_app()
    assert app.test_cli_runner().invoke(args=["init-db"]).exit_code == 0
    client = app.test_client()
    assert client.get("/api/auth/demo").status_code == 404
    assert write(client, "auth/demo-login", {"alias": "admin"}).status_code == 404
    assert client.get("/api/auth/me").status_code == 401
    with app.app_context():
        assert db.session.scalar(db.select(db.func.count()).select_from(User)) == 0


@pytest.mark.parametrize("key,value", [
    ("APP_ENV", "production"), ("APP_ENV", ""), ("FLASK_ENV", "production"),
    ("DATABASE_URL", "sqlite:////app/instance/finansea.db"),
    ("WEBSITE_SITE_NAME", "test"), ("CONTAINER_APP_NAME", "test"),
    ("AZURE_ENV_NAME", "test"), ("DEMO_MODE", "typo"),
])
def test_unsafe_start_aborts(monkeypatch, key, value):
    configure(monkeypatch)
    monkeypatch.setenv(key, value)
    with pytest.raises(RuntimeError, match="DEMO_MODE"):
        memory_app()


def test_three_roles_and_customer_scope(demo):
    assert demo.test_cli_runner().invoke(args=["demo-customers"]).exit_code == 0
    for alias, role, count in (("admin", "admin", 4), ("artur", "berater", 2), ("marius", "berater", 2)):
        client = demo.test_client()
        previous = client.get("/api/auth/csrf").json["csrf"]
        result = write(client, "auth/demo-login", {"alias": alias})
        assert result.status_code == 200 and result.json["csrf"] != previous
        assert "HttpOnly" in result.headers["Set-Cookie"]
        assert client.get_cookie("finansea_local_demo")
        profile = client.get("/api/auth/me").json["user"]
        assert profile["role"] == role and profile["email"] == f"{alias}@example.com"
        assert client.get("/api/users").status_code == (200 if role == "admin" else 403)
        assert client.get("/api/customers/count").json["active"] == count
        rows = client.get("/api/customers").json["customers"]
        if role == "berater":
            assert all(row["advisor_id"] == profile["id"] for row in rows)
            foreign = 3 if alias == "artur" else 1
            assert client.get(f"/api/customers/{foreign}").status_code == 404
        assert write(client, "auth/logout").status_code == 204
        assert client.get("/api/auth/me").status_code == 401


def test_rejects_manipulated_disabled_and_replaced_accounts(demo):
    client = demo.test_client()
    assert client.get("/api/auth/demo", base_url="http://external.example.com").status_code == 400
    assert client.post("/api/auth/demo-login", json={"alias":"admin"}).status_code == 403
    csrf = client.get("/api/auth/csrf").json["csrf"]
    assert client.post("/api/auth/demo-login", json={"alias":"admin"}, headers={
        "Origin": "http://external.example.com", "X-CSRF-Token": csrf,
    }).status_code == 403
    with demo.app_context():
        db.session.add(User(email="other@example.com", role="admin", full_name="Demo",
                            password_hash=generate_password_hash(token_urlsafe())))
        db.session.commit()
    for data in ({"alias":"other"}, {"alias":"admin@example.com"}, {"alias":[]},
                 {"email":"other@example.com"}, {"id":4}, {"alias":"admin","user_id":4}):
        assert write(client, "auth/demo-login", data).status_code == 400
    assert client.get("/api/auth/me").status_code == 401
    admin = demo.test_client()
    assert write(admin, "auth/demo-login", {"alias":"admin"}).status_code == 200
    assert write(admin, "users/2", {"is_active":False}, "PATCH").status_code == 200
    assert write(client, "auth/demo-login", {"alias":"artur"}).status_code == 403
    assert write(admin, "users/3", {"role":"admin"}, "PATCH").status_code == 200
    assert write(client, "auth/demo-login", {"alias":"marius"}).status_code == 403
    assert write(admin, "users/2", {"email":"old@example.com"}, "PATCH").status_code == 200
    assert write(admin, "users/4", {"email":"artur@example.com","role":"berater"}, "PATCH").status_code == 200
    assert demo.test_cli_runner().invoke(args=["init-db"]).exit_code == 0
    assert write(client, "auth/demo-login", {"alias":"artur"}).status_code == 403


def test_existing_password_and_profile_survive(monkeypatch):
    configure(monkeypatch)
    app = memory_app()
    app.password = token_urlsafe()
    stored = generate_password_hash(app.password)
    with app.app_context():
        db.create_all()
        db.session.add(User(full_name="Eigener Name", email="artur@example.com", password_hash=stored))
        db.session.commit()
    for _ in range(2):
        assert app.test_cli_runner().invoke(args=["init-db"]).exit_code == 0
    with app.app_context():
        user = db.session.get(User, 1)
        assert user.full_name == "Eigener Name" and user.password_hash == stored
        assert db.session.scalar(db.select(db.func.count()).select_from(User)) == 3
    assert login(app.test_client(), "artur").status_code == 200
