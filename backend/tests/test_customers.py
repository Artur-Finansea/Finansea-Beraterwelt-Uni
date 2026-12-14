from datetime import datetime
from secrets import token_urlsafe

import pytest
from sqlalchemy import inspect
from werkzeug.security import generate_password_hash

from test_auth import login, write
from app import AdvisorChange, Consultation, Customer, Task, User, create_app, db


@pytest.fixture
def accounts():
    app = create_app(dict(TESTING=True, SQLALCHEMY_DATABASE_URI="sqlite:///:memory:",
                          SESSION_COOKIE_SECURE=False))
    app.password = token_urlsafe()
    runner = app.test_cli_runner()
    assert runner.invoke(args=["init-db"]).exit_code == 0
    assert runner.invoke(args=["demo-users"], input=(app.password + "\n") * 6).exit_code == 0
    clients = []
    for alias in ("admin", "artur", "marius"):
        client = app.test_client()
        assert login(client, alias).status_code == 200
        clients.append(client)
    return clients


def create(client, **extra):
    return write(client, "customers", {"first_name": "Jana", "last_name": "Müller", **extra})


def edit(client, key, **data):
    return write(client, f"customers/{key}", data, "PATCH")


def count(client):
    return client.get("/api/customers/count").json["active"]


def test_advisor_create_search_edit_archive(accounts):
    admin, artur, marius = accounts
    result = create(artur, postal_code="01234", birth_date="2000-02-29", phone="+49 000 000")
    assert result.status_code == 201
    row = result.json["customer"]
    assert row["customer_number"] == "K-000001" and row["advisor_id"] == 2
    assert row["postal_code"] == "01234" and row["birth_date"] == "2000-02-29"
    for query in ("MÜLLER Jana", "K-000001"):
        assert len(artur.get("/api/customers", query_string={"q": query}).json["customers"]) == 1
    assert not artur.get("/api/customers?q=%25").json["customers"]
    assert edit(artur, 1, city="Bonn", phone="").json["customer"]["phone"] is None
    assert admin.get("/api/customers/1").json["customer"]["city"] == "Bonn"
    assert [count(c) for c in accounts] == [1, 1, 0]
    assert edit(artur, 1, is_archived=True).status_code == 200
    assert count(admin) == 0
    assert not artur.get("/api/customers").json["customers"]
    assert len(artur.get("/api/customers?status=archived").json["customers"]) == 1
    assert edit(artur, 1, is_archived=False).status_code == 200
    assert count(artur) == 1 and count(marius) == 0
    assert write(admin, "customers/1", method="DELETE").status_code == 405


def test_admin_filter_and_validation(accounts):
    admin, artur, marius = accounts
    for invalid in (None, 1, True, 999, 3.0, "2", [], 2**64):
        assert create(admin, advisor_id=invalid).status_code == 400
    assert create(admin).status_code == 400
    assert create(admin, advisor_id=2).status_code == 201
    assert create(marius).status_code == 201
    all_rows = admin.get("/api/customers").json["customers"]
    assert len({c["customer_number"] for c in all_rows}) == 2
    assert len(admin.get("/api/customers?advisor_id=3").json["customers"]) == 1
    assert artur.get("/api/customers?advisor_id=3").status_code == 403
    assert admin.get("/api/customers?status=other").status_code == 400
    assert write(admin, "users/3", {"is_active":False}, "PATCH").status_code == 200
    assert create(admin, advisor_id=3).status_code == 400
    assert edit(admin, 1, advisor_id=3).status_code == 400
    assert edit(admin, 1, is_archived=True).status_code == 200
    assert edit(admin, 1, is_archived=False).status_code == 200


def test_cross_account_access_and_manipulation(accounts):
    admin, artur, marius = accounts
    assert create(artur).status_code == 201
    assert create(artur, advisor_id=3).status_code == 403
    assert edit(artur, 1, advisor_id=3).status_code == 403
    for path in ("/api/customers/1", "/api/customers/12345"):
        response = marius.get(path)
        assert response.status_code == 404 and response.json == {"error": "Kundenakte nicht gefunden."}
    for data in ({"first_name":"Fremd"}, {"advisor_id":3}, {"is_archived":True}):
        assert edit(marius, 1, **data).status_code == 404
    assert not marius.get("/api/customers?status=all&q=Jana").json["customers"]
    for field in ({"first_name":" "}, {"email":"kein-adressformat"}, {"birth_date":"2999-01-01"},
                  {"mobile":"abc"}, {"postal_code":"123"}, {"phone":42}, {"is_archived":"false"},
                  {"last_name":"x"*101}, {"customer_number":"K-000001"}, {"id":5}, {"demo_key":"x"}):
        assert edit(admin, 1, **field).status_code == 400
    assert count(artur) == 1


def test_unauthenticated_and_csrf(accounts):
    admin, artur, _ = accounts
    anonymous = admin.application.test_client()
    for path in ("", "/count", "/1"):
        assert anonymous.get("/api/customers" + path).status_code == 401
    assert create(anonymous).status_code == 401
    assert edit(anonymous, 1, city="Bonn").status_code == 401
    assert artur.post("/api/customers", json={}).status_code == 403
    assert artur.patch("/api/customers/1", json={}).status_code == 403


def test_transfer_keeps_consultations_tasks_and_previous_advisor(accounts):
    admin, artur, marius = accounts
    create(artur)
    with admin.application.app_context():
        db.session.add(Consultation(customer_id=1, advisor_id=2, meeting_at=datetime(2026,1,1),
                                    subject="Demo", consultation_type="Beratung"))
        db.session.add(Task(customer_id=1, assigned_to=2, created_by=1, title="Demo"))
        db.session.commit()
    assert edit(admin, 1, advisor_id=3).status_code == 200
    assert [count(c) for c in accounts] == [1, 0, 1]
    assert artur.get("/api/customers/1").status_code == 404
    assert edit(artur, 1, city="Bonn").status_code == 404
    assert edit(marius, 1, city="Köln").status_code == 200
    with admin.application.app_context():
        history = db.session.get(AdvisorChange, 1)
        assert (history.previous_id, history.next_id, history.changed_by) == (2, 3, 1)
        assert db.session.get(Consultation, 1).advisor_id == 2
        assert db.session.get(Task, 1).assigned_to == 2


def test_explicit_demo_is_repeatable(accounts):
    admin, artur, marius = accounts
    runner = admin.application.test_cli_runner()
    assert count(admin) == 0
    assert runner.invoke(args=["demo-customers"]).exit_code == 0
    assert [count(c) for c in accounts] == [4, 2, 2]
    edit(admin, 1, first_name="Geändert", advisor_id=3)
    assert runner.invoke(args=["demo-customers"]).exit_code == 0
    assert [count(c) for c in accounts] == [4, 1, 3]
    assert marius.get("/api/customers/1").json["customer"]["first_name"] == "Geändert"


def test_additive_legacy_migration_with_relationships():
    app = create_app(dict(TESTING=True, SQLALCHEMY_DATABASE_URI="sqlite:///:memory:"))
    with app.app_context():
        with db.engine.begin() as conn:
            User.__table__.create(conn)
            conn.exec_driver_sql("""CREATE TABLE customers (
                id INTEGER PRIMARY KEY, first_name VARCHAR(100) NOT NULL, last_name VARCHAR(100) NOT NULL,
                email VARCHAR(255), phone VARCHAR(50), advisor_id INTEGER NOT NULL REFERENCES users(id),
                is_archived BOOLEAN NOT NULL, created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP)""")
            Consultation.__table__.create(conn)
            Task.__table__.create(conn)
        db.session.add(User(id=1, full_name="Demo", email="legacy@example.com",
                            password_hash=generate_password_hash(token_urlsafe())))
        db.session.flush()
        db.session.execute(db.text("""INSERT INTO customers (id,first_name,last_name,advisor_id,is_archived)
                                   VALUES (42,'Fiktiv','Alt',1,1)"""))
        db.session.add(Consultation(customer_id=42, advisor_id=1, meeting_at=datetime(2025,1,1),
                                    subject="Alt", consultation_type="Erstgespräch"))
        db.session.add(Task(customer_id=42, assigned_to=1, created_by=1, title="Alt"))
        db.session.commit()
    for _ in range(2):
        result = app.test_cli_runner().invoke(args=["init-db"])
        assert result.exit_code == 0, result.exception
    with app.app_context():
        customer = db.session.get(Customer, 42)
        assert customer.customer_number == "K-000042" and customer.is_archived
        assert customer.updated_at == customer.created_at and customer.advisor.id == 1
        assert customer.consultations[0].advisor_id == customer.tasks[0].assigned_to == 1
        assert not db.session.execute(db.text("PRAGMA foreign_key_check")).all()
        assert any(index["unique"] and index["name"] == "ux_customer_number"
                   for index in inspect(db.engine).get_indexes("customers"))
