from test_auth import write
from test_customers import accounts, create, edit
from app import db, Customer, ScenarioRevision

BASE = "customers/1/scenarios"


def plan(rate="100"):
    return dict(name="A", type="Police", mode="Neu", asset="ETF", remuneration="Brutto",
                source="Fiktives Beispiel", months="360", rate=rate, duration="360",
                interval="1", timing="late", dynamic="0", lump="0", extras="0",
                market="0", inflation="0", basis="gross", fund="0", trade="0",
                alphaMode="amount", alpha="0", spread="0", beta="0", gamma="0",
                piece="0", entry="0", extraCost="0", load="0", fee="0", service="0",
                location="external", financing="Nein")


def pair(**changes):
    return dict(products=[plan(), {**plan(), "name": "B", **changes}])


def test_confirm_binding_and_presentation(accounts):
    admin, a, b = accounts
    create(a)
    data = pair(rate="125")
    path = BASE + "/preview"
    response = write(a, path, data).json
    assert response["status"] == "confirmation_required" and "results" not in response
    assert any(n["delta"] == "9000.00" for n in response["notices"])
    data.update(token=response["token"], reason="Interner Test")
    assert write(admin, path, data).json["status"] == "confirmation_required"
    assert write(a, BASE+"/present", data).status_code == 400
    public = write(a, BASE+"/present", dict(data, release=True)).json
    assert "Interner Test" not in str(public) and "source" not in str(public)
    assert [r["closing"] for r in public["results"]] == ["36000.00", "45000.00"]
    data["products"][1]["rate"] = "130"
    changed = write(a, path, data).json
    assert "results" not in changed and any(n["delta"] == "10800.00" for n in changed["notices"])
    assert write(a, path, dict(data, token=123)).status_code == 400


def test_access_and_private_template(accounts):
    admin, a, b = accounts
    create(a)
    url = BASE+"/templates"
    t = write(a, url, dict(product=plan())).json["items"][0]
    assert t["source"] and "rate" not in t and "fee" not in t
    assert admin.get("/api/"+url).json["items"] == []
    assert a.post("/api/"+BASE+"/preview",json=pair()).status_code == 403
    row = write(a, BASE, pair()).json
    for path in [BASE, BASE+"/preview", url, BASE+"/present"]:
        assert write(b, path, pair()).status_code == 404
    edit(admin, 1, advisor_id=3)
    assert b.get("/api/"+BASE).json["rows"] == []
    assert b.get("/api/"+BASE+"/"+row["id"]).status_code == 404
    assert write(a, BASE+"/preview", pair()).status_code == 404
    assert b.get("/api/"+url).json["items"] == []
    edit(admin, 1, is_archived=True)
    assert write(b, url, dict(product=plan())).status_code == 409


def test_snapshots_and_migration(accounts):
    _, a, _ = accounts
    create(a)
    with a.application.app_context():
        ScenarioRevision.__table__.drop(db.engine)
    assert a.application.test_cli_runner().invoke(args=["init-db"]).exit_code == 0
    with a.application.app_context():
        assert db.session.get(Customer, 1).first_name == "Jana"
    draft = write(a, BASE, dict(products=[{},{}])).json
    assert draft["status"] == "incomplete"
    path = BASE+"/"+draft["id"]
    body = dict(pair(), revision=1, results=["fake"])
    second = write(a, path, body, "PUT").json
    assert second["data"]["results"][0]["closing"] == "36000.00"
    assert write(a, path, body, "PUT").status_code == 409
    assert a.get("/api/"+path+"?revision=1").json["status"] == "incomplete"
    assert write(a, path, dict(body, revision=2, closed=True), "PUT").status_code == 201
    assert write(a, path, dict(body, revision=3), "PUT").status_code == 409


def test_p10_and_missing_cost(accounts):
    _, a, _ = accounts
    create(a)
    data = pair()
    for product in data["products"]:
        product.update(months="24", duration="24", alpha="60", spread="12",
                       dynamic="5", gamma="1,2", beta="2")
    path = BASE+"/preview"
    result = write(a, path, data).json["results"][0]
    assert (result["paid"],result["costs"],result["closing"]) == ("2460.00","135.33","2324.67")
    data["products"][0]["gamma"] = ""
    assert write(a, path, data).json["status"] == "incomplete"
    data["products"][0]["gamma"] = "-1"
    assert write(a, path, data).json["status"] == "error"


def test_reopen_confirmed_and_list_latest(accounts):
    _, a, _ = accounts
    create(a)
    data = pair(rate="125")
    data.update(token=write(a, BASE+"/preview", data).json["token"], reason="Budgetvergleich")
    row = write(a, BASE, data).json
    path = BASE+"/"+row["id"]
    saved = a.get("/api/"+path).json["data"]
    assert saved["reason"] == "Budgetvergleich"
    # Wie das Formular ausschließlich Eingaben, Nachweis und Begründung senden.
    saved = {k: saved[k] for k in ("products", "token", "reason")}
    assert write(a, BASE+"/present", dict(saved, release=True)).status_code == 200
    assert write(a, path, dict(saved, revision=1, closed=True), "PUT").status_code == 201
    latest = a.get("/api/"+BASE).json["rows"]
    assert len(latest) == 1 and latest[0]["revision"] == 2 and latest[0]["closed"]


def test_existing_net_and_financing(accounts):
    _, a, _ = accounts
    create(a)
    data = pair()
    for product in data["products"]:
        product.update(mode="Bestand", asof="2026-12-22", initial="2000", transfer="1800",
                       plan="1:100; 2:100", first="13", basis="net", fund="5",
                       financing="Ja", fee="120", term="12", principal="10", interest="1",
                       fees="0", settlement="0")
    result = write(a, BASE+"/preview", data).json["results"][0]
    assert result["closing"] == "2000.00"
    assert result["expense"] == "332.00" and result["costs"] is None
    data["products"][0]["asset"] = "Unbekannt"
    assert write(a, BASE+"/preview", data).json["status"] == "error"
