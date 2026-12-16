from datetime import datetime
from sqlalchemy import inspect

from test_auth import write
from test_customers import accounts, create, edit
from test_meetings import start, change
from app import db, Consultation, create_app
from history import KINDS


def new(client, kind=KINDS[0], day="2026-12-15", status="Geplant", **extra):
    return write(client, "customers/1/advice", dict(kind=kind, date=day, subject="Jahresplanung",
                                                    status=status, **extra))


def path(mid, cid=1):
    return f"customers/{cid}/history/{mid}"


def save(client, row, status="Entwurf", **changes):
    body = {k: row[k] for k in ("date","subject","shared","revision")}
    return write(client, path(row["id"]), {**body, **row["fields"], "status":status,
                                           "notes":row.get("notes",""), **changes}, "PATCH")


def rows(client, **filters):
    return client.get("/api/history", query_string=filters).json["rows"]


def test_kinds_filters_and_dates(accounts):
    admin, a, b = accounts
    create(a)
    for i, kind in enumerate(KINDS):
        assert new(a, kind, f"2026-11-0{i+1}").status_code == 201
    assert [r["kind"] for r in rows(admin)] == list(reversed(KINDS))
    assert len(rows(a,q="MÜLLER k-000001",status="Geplant")) == 6
    assert len(rows(a,kind="Vertragsberatung")) == 1
    assert len(rows(a,**{"from":"2026-11-02","to":"2026-11-04"})) == 3
    assert not rows(b,q="Jahresplanung") and not rows(a,customer_id=2)
    assert not rows(a,status="Entwurf")
    assert a.get("/api/history?from=2026-11-31").status_code == 400
    assert a.get("/api/history?kind=Unbekannt").status_code == 400
    assert a.application.test_client().get("/api/history").status_code == 401
    assert new(a, kind="Erstgespräch").status_code == 400
    assert new(a, advisor_id=3).status_code == 400


def test_resume_close_append_only(accounts):
    admin, a, b = accounts
    create(a)
    first = start(a)
    final = change(a,first,"Abgeschlossen",goals="Reise",expectations="Klarheit",security="privat",
                   review="Rücklagen",notes="intern",share=["goals","expectations","review"]).json
    row = new(a).json
    assert row["source"]["id"] == first["id"]
    assert row["fields"]["wishes"] == "Reise\nKlarheit"
    assert row["fields"]["needs"] == "Rücklagen"
    assert "privat" not in str(row) and "intern" not in str(row)
    assert len(rows(a,kind="Erstgespräch")) == 1
    assert save(a,row,followup="x").status_code == 400
    assert save(a,row,"Abgeschlossen",recommendations="Abgleichen").status_code == 400
    draft = save(a,row,notes="Notiz",decisions="Vertagen",followup="2027-01-15T12:00").json
    assert save(a,row).status_code == 409
    url = path(row["id"])
    assert a.get("/api/"+url).json == draft
    draft = write(a,url,dict(revision=draft["revision"],questions="Neue Frage"),"PATCH").json
    assert draft["notes"] == "Notiz" and draft["fields"]["decisions"] == "Vertagen"
    assert write(a,url+"/addenda",dict(body="vorzeitig",shared=True)).status_code == 409
    closed = save(admin,draft,"Abgeschlossen",agreements="Unterlagen",shared=True).json
    assert closed["author_id"] == 2 and closed["status"] == "Abgeschlossen"
    assert save(admin,closed).status_code == 409 and save(a,closed).status_code == 409
    for shared in (False,True):
        result = write(a,url+"/addenda",dict(body="Nachtrag",shared=shared))
        assert result.status_code == 201 and result.json["fields"] == closed["fields"]
    assert len(result.json["addenda"]) == 2
    assert result.json["addenda"][0]["author_id"] == 2
    assert result.json["addenda"][0]["created"].endswith("Z")
    assert write(a,url+"/addenda",{}, "PATCH").status_code == 405
    assert write(a,path(first["id"])+"/addenda",dict(body="Zusatz",shared=True)).status_code == 201
    assert a.get("/api/customers/1/meetings/1").json == final
    aborted=save(a,new(a).json,"Abgebrochen").json
    assert save(a,aborted).status_code == 409


def test_transfer_and_cross_customer(accounts):
    admin,a,b=accounts
    create(a)
    create(b)
    change(a,start(a),"Abgeschlossen",goals="Reise",notes="Geheim",share=["goals"])
    draft=new(a).json
    save(a,new(a).json,"Abgeschlossen",notes="unsichtbar")
    shared=save(a,new(a).json,"Abgeschlossen",shared=True,notes="intern").json
    url=path(shared["id"])
    assert b.get("/api/"+url).status_code == 404
    assert b.get("/api/"+path(shared["id"],2)).status_code == 404
    assert save(b,shared).status_code == 404
    assert new(b).status_code == 404
    assert write(b,url+"/addenda",dict(body="Nein",shared=True)).status_code == 404
    for flag in (True,False):
        write(a,url+"/addenda",dict(body=str(flag),shared=flag))
    edit(admin,1,advisor_id=3)
    assert not rows(a) and len(rows(b)) == 2
    assert not rows(b,q="intern")
    assert a.get("/api/"+url).status_code == 404
    assert save(a,draft).status_code == 404
    assert b.get("/api/"+path(draft["id"])).status_code == 404
    visible=b.get("/api/"+url).json
    assert "notes" not in visible and "source" not in visible
    assert [x["body"] for x in visible["addenda"]] == ["True"]
    assert admin.get("/api/"+url).json["notes"] == "intern"
    assert new(b).json["source"]["answers"] == {"goals":"Reise"}
    edit(admin,1,is_archived=True)
    assert new(b).status_code == 409
    assert write(b,url+"/addenda",dict(body="Test",shared=True)).status_code == 409


def test_upgrade_from_007_preserves_first_and_legacy():
    app = create_app(dict(TESTING=True, SQLALCHEMY_DATABASE_URI="sqlite:///:memory:",SESSION_COOKIE_SECURE=False))
    with app.app_context():
        db.metadata.create_all(db.engine,tables=[t for t in db.metadata.sorted_tables
                                                if t.name not in {"advice","consultation_addenda"}])
    from secrets import token_urlsafe
    from test_auth import login
    app.password=token_urlsafe()
    runner=app.test_cli_runner()
    assert runner.invoke(args=["demo-users"],input=(app.password+"\n")*6).exit_code==0
    a=app.test_client()
    login(a,"artur")
    create(a)
    original=start(a)
    with app.app_context():
        db.session.add(Consultation(customer_id=1,advisor_id=2,consultation_type="Beratung",
                                    subject="Altbestand",meeting_at=datetime(2024,1,1)))
        db.session.commit()
    for _ in range(2):
        assert runner.invoke(args=["init-db"]).exit_code == 0
    with app.app_context():
        assert {"advice","consultation_addenda"} <= set(inspect(db.engine).get_table_names())
    assert a.get("/api/customers/1/meetings/1").json==original
    assert [r["format"] for r in rows(a)]==["first","legacy"]
    assert rows(a,status="Geplant")[0]["subject"]=="Altbestand"
