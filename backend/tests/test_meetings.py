from datetime import datetime
import pytest
from sqlalchemy import inspect
from test_auth import write
from test_customers import accounts, create, edit
from app import db, Consultation, create_app
from meetings import calculate, DEFAULTS

BASE = "customers/1/meetings"
DAY = "2026-12-15"


def start(client):
    result = write(client, BASE, {"date": DAY})
    assert result.status_code == 201
    return result.json


def change(client, row, status="Entwurf", **answers):
    body = dict(date=DAY, answers={**row["answers"], **answers}, status=status,
                revision=row.get("revision", 1))
    return write(client, BASE+"/"+str(row["id"]), body, "PATCH")


def test_resume_close_and_transfer(accounts):
    admin, artur, marius = accounts
    create(artur)
    assert write(marius, BASE, {"date": DAY}).status_code == 404
    assert artur.post("/api/"+BASE, json={"date": DAY}).status_code == 403
    row = start(artur)
    url = "/api/"+BASE+"/1"
    assert marius.get(url).status_code == 404
    assert change(marius, row).status_code == 404
    assert artur.get(url.replace("customers/1", "customers/2")).status_code == 404
    saved = change(artur, row, goals="Haus", expectations="Ruhe", notes="intern", step=5,
                   net="3000", share=["goals", "house"], house={"care":"Zu prüfen"}).json
    assert saved["results"]["loss"] == 630
    assert change(artur, row).status_code == 409
    assert artur.get(url).json == saved
    assert admin.get(url).json["answers"]["notes"] == "intern"
    final = change(artur, saved, "Abgeschlossen").json
    assert change(admin, final).status_code == 409
    assert change(artur, final).status_code == 409
    draft = start(artur)
    assert change(artur, start(artur), "Abgeschlossen").status_code == 200
    aborted = change(artur, start(artur), "Abgebrochen", share=["numbers"]).json
    assert change(artur, aborted).status_code == 409
    assert edit(admin,1,advisor_id=3).status_code == 200
    assert artur.get(url).status_code == 404
    assert change(artur,draft).status_code == 404
    assert marius.get("/api/"+BASE+"/2").status_code == 404
    assert change(marius,draft).status_code == 404
    assert len(marius.get("/api/"+BASE).json["meetings"]) == 1
    public = marius.get(url).json
    assert public["author_id"] == 2 and public["restricted"]
    assert public["answers"] == {"goals":"Haus","house":{"care":"Zu prüfen"}}
    assert "results" not in public
    assert admin.get(url).json == final
    assert start(marius)["author_id"] == 3


def test_validation_and_calendar(accounts):
    _, artur, _ = accounts
    create(artur)
    assert write(artur, BASE, {"date":"2026-02-31"}).status_code == 400
    row = start(artur)
    for invalid in [dict(share=["notes"]),dict(net="-1"),dict(gross=True),dict(net="NaN"),
                    dict(years="1.5"),dict(inflation="16"),dict(documents=["info"]),
                    dict(step=10),dict(house={"care":"x"}),dict(author_id=1),
                    dict(notes="x"*801),dict(followup="2026-12-01T10:00:25"),
                    dict(deadline="2026-12-16",followup="2026-12-16T10:30")]:
        assert change(artur,row,"Abgeschlossen",**invalid).status_code == 400
    assert change(artur,row,"Abgeschlossen",deadline="2026-12-16",followup="2026-12-17T10:30",
                  decision="Ja",documents=["pay"],share=["numbers"]).status_code == 200


def test_model():
    result = calculate(dict(DEFAULTS, net="3000",gross="4000",salaries="13",years="45",
                            housing="3500",wish="2500",horizon="35",covered="500",target="2000"))
    assert result["net"] == 3250 and result["surplus"] == -250
    assert result["protection"] == 1500
    assert result["future"] == pytest.approx(2500*1.025**35)
    assert result["pension"] == pytest.approx(52000/51944*45*42.52)
    assert result["gap"] == pytest.approx(2500-result["pension"])
    assert calculate(dict(DEFAULTS,gross="99999"))["points"] == pytest.approx(101400/51944)
    assert calculate(DEFAULTS)["gap"] == 0


def test_additive_upgrade():
    app = create_app(dict(TESTING=True, SQLALCHEMY_DATABASE_URI="sqlite:///:memory:"))
    with app.app_context():
        db.metadata.create_all(db.engine,tables=[t for t in db.metadata.sorted_tables
                                                if t.name not in {"first_meetings","advice","consultation_addenda"}])
        from app import User, Customer
        from secrets import token_urlsafe
        from werkzeug.security import generate_password_hash
        author = User(full_name="Demo", email="test@example.com", password_hash=generate_password_hash(token_urlsafe()))
        customer = Customer(first_name="Nora",last_name="Fiktiv",advisor=author)
        db.session.add(Consultation(customer=customer,advisor=author,consultation_type="Beratung",
                                    subject="Altbestand",meeting_at=datetime(2026,1,1)))
        db.session.commit()
        for _ in range(2):
            assert app.test_cli_runner().invoke(args=["init-db"]).exit_code == 0
        assert "first_meetings" in inspect(db.engine).get_table_names()
        assert db.session.get(Consultation,1).subject == "Altbestand"
