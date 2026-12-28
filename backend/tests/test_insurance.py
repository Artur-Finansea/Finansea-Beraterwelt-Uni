from io import BytesIO
from pypdf import PdfReader
from sqlalchemy import inspect
from test_auth import write
from test_customers import accounts, create, edit
from app import db, create_app, Customer, User
from insurance_math import compare, ACTIONS
from secrets import token_urlsafe
from werkzeug.security import generate_password_hash

ROOT = "customers/1/contracts"
URL = "/api/" + ROOT
DATA = dict(sector="Hausrat", company="Mustersee", premium="10,01", notes="PRIVAT",
            number="VERTRAULICH", features=[dict(label="Glas", value="Nein")])
CHANGE = dict(action="Wechseln", contract=1, company="Testsee", premium="96", frequency="Jährlich",
              acceptance="Ausstehend", decision="Angenommen", reason="Mehr Umfang",
              features=[dict(label="Glas", value="Ja", rating="Verbesserung")])
PLAN = dict(name="Entwurf A", basis={"1":1}, actions=[CHANGE], cost="30")


def test_contracts_and_permissions(accounts):
    admin, a, b = accounts
    create(a)
    assert a.post(URL, json=DATA).status_code == 403
    assert b.get(URL).status_code == write(b, ROOT, DATA).status_code == 404
    for i in [1, 2]:
        assert write(a, ROOT, DATA).json["id"] == i
    result = admin.get(URL).json
    assert len(result["contracts"]) == 2 and result["current"]["before"] == "240.24"
    assert "PRIVAT" not in str(result)
    assert write(a, ROOT, dict(DATA, premium="-1")).status_code == 400
    assert write(a, ROOT, dict(DATA, start="2026-02-31")).status_code == 400
    data = dict(DATA, revision=1, premium="15")
    assert write(a, ROOT+"/1", data, "PATCH").json["revision"] == 2
    assert write(a, ROOT+"/1", data, "PATCH").status_code == 409
    assert write(a, ROOT+"/plans", PLAN).status_code == 409
    edit(admin,1,advisor_id=3)
    assert a.get(URL).status_code == 404
    assert "PRIVAT" not in str(b.get(URL).json)
    assert write(b, ROOT+"/1", dict(data, revision=2, notes="NEU"), "PATCH").status_code == 200
    edit(admin,1,advisor_id=2)
    assert a.get(URL).json["contracts"][0]["notes"] == "PRIVAT"


def test_plans_history_and_pdf(accounts):
    admin, a, b = accounts
    create(a)
    write(a, ROOT, DATA)
    path = ROOT+"/plans"
    for i in [1,2]:
        assert write(a,path,dict(PLAN,name=str(i))).json["id"] == i
    assert write(a,path,dict(PLAN,actions=[CHANGE, CHANGE])).status_code == 400
    assert write(a,path,dict(PLAN,actions=[dict(CHANGE,contract=88)])).status_code == 400
    final = dict(PLAN,revision=1,closed=True,shared=True)
    assert write(a,path+"/1",final,"PATCH").json["revision"] == 2
    assert write(a,path+"/1",dict(final,revision=2),"PATCH").status_code == 409
    assert write(a,path+"/2",dict(PLAN,revision=1),"PATCH").status_code == 200
    assert write(a,path+"/2",dict(PLAN,revision=1),"PATCH").status_code == 409
    assert write(a,path,dict(PLAN,closed=True)).status_code == 201
    url = URL+"/plans/1/2"
    result = a.get(url).json["view"]
    assert result["monthly"] == ["10.01","8.00","-2.01"] and result["cost"] == "30.00"
    assert result["rows"][0]["differences"][0]["rating"] == "Verbesserung"
    assert a.get(URL).json["contracts"][0]["company"] == "Mustersee"
    for link in [url+"/pdf",URL+"/pdf"]:
        assert b.get(link).status_code == 404
        pdf = a.get(link)
        assert pdf.mimetype == "application/pdf"
        text = "".join(page.extract_text() for page in PdfReader(BytesIO(pdf.data)).pages)
        assert "Mustersee" in text and "PRIVAT" not in text and "VERTRAULICH" not in text
    assert "Mehr Umfang" in "".join(p.extract_text() for p in PdfReader(BytesIO(a.get(url+"/pdf").data)).pages)
    write(a,ROOT+"/1",dict(DATA,revision=1,premium="20"),"PATCH")
    assert a.get(url).json["view"] == result
    assert "PRIVAT" not in str(result) and "VERTRAULICH" not in str(result)
    edit(admin,1,advisor_id=3)
    assert b.get(url).status_code == 200 and a.get(url).status_code == 404
    assert b.get(URL+"/plans/1/1").status_code == b.get(URL+"/plans/2/2").status_code == 404
    assert b.get(URL+"/plans/3/1/pdf").status_code == 404
    assert len(b.get(URL).json["plans"]) == 1


def test_every_action(accounts):
    _, a, _ = accounts
    create(a)
    write(a, ROOT, DATA)
    for action, expected in zip(ACTIONS, ["120.12","96.00","96.00","216.12","0.00","120.12","120.12"], strict=True):
        change = dict(action=action,contract=1)
        if action in ("Wechseln","Anpassen","Neu abschließen"):
            change = dict(CHANGE,action=action)
        if action == "Neu abschließen":
            change.update(contract=None,sector="Hausrat")
        view = write(a, ROOT+"/preview", dict(PLAN,actions=[change])).json
        assert view["after"] == view["sectors"][0]["after"] == expected
    assert not a.get(URL).json["plans"]


def test_frequencies_rounding_unknown():
    def row(frequency, premium="10.01", status="Aktiv"):
        return dict(id=1,sector="Kfz",features=[],frequency=frequency,premium=premium,status=status)
    for f, annual in zip(["Monatlich","Vierteljährlich","Halbjährlich","Jährlich"],["120.12","40.04","20.02","10.01"]):
        assert compare([row(f)],[])["before"] == annual
    assert compare([row("Jährlich","0.06")],[])["monthly"][0] == "0.01"
    assert compare([row("Jährlich","")],[])["delta"] is None
    assert compare([row("Jährlich","","Beitragsfrei")],[])["before"] == "0.00"
    assert compare([],[])["percent"] is None


def test_unknown_implementation_and_archived_access(accounts):
    admin, a, _ = accounts
    create(a)
    write(a, ROOT, dict(DATA, premium="", features=[dict(label="Glas",value="")]))
    current = a.get(URL).json["current"]
    assert current["before"] is None
    assert current["rows"][0]["current"]["features"][0]["value"] == "Unbekannt"
    change = dict(CHANGE, implemented="2020-01-01")
    for fields in [{}, dict(acceptance="Bestätigt", decision="Abgelehnt"),
                   dict(acceptance="Bestätigt", implemented="2999-01-01")]:
        assert write(a,ROOT+"/plans",dict(PLAN,actions=[dict(change,**fields)])).status_code == 400
    accepted = dict(change, acceptance="Bestätigt")
    assert write(a,ROOT+"/plans",dict(PLAN,actions=[accepted])).status_code == 201
    assert a.get(URL).json["current"]["rows"] == current["rows"]
    edit(admin,1,is_archived=True)
    assert a.get(URL).status_code == 200
    assert write(a,ROOT,DATA).status_code == write(admin,ROOT+"/plans",PLAN).status_code == 409


def test_large_concept_and_long_pdf(accounts):
    _, a, _ = accounts
    create(a)
    items = [dict(CHANGE, action="Neu abschließen", contract=None, sector="Fiktiv",
                  reason="Beispieltext " * 85, company=f"Versicherer {i}") for i in range(20)]
    result = write(a, ROOT+"/plans", dict(PLAN,basis={},actions=items))
    assert result.status_code == 201
    pdf = PdfReader(BytesIO(a.get(URL+"/plans/1/1/pdf").data))
    assert len(pdf.pages) > 2
    assert "Versicherer 19" in "".join(p.extract_text() for p in pdf.pages)


def test_additive_upgrade_008():
    app = create_app(dict(TESTING=True, SQLALCHEMY_DATABASE_URI="sqlite:///:memory:"))
    with app.app_context():
        db.metadata.create_all(db.engine,tables=[t for t in db.metadata.sorted_tables if not t.name.startswith("insurance_")])
        db.session.add(User(email="test@example.org",full_name="Demo",role="berater",
                            password_hash=generate_password_hash(token_urlsafe())))
        db.session.flush()
        db.session.add(Customer(first_name="Alt",last_name="Bestand",advisor_id=1))
        db.session.commit()
    for _ in range(2):
        assert app.test_cli_runner().invoke(args=["init-db"]).exit_code == 0
    with app.app_context():
        assert db.session.get(Customer,1).advisor.full_name == "Demo"
        assert len([t for t in inspect(db.engine).get_table_names() if t.startswith("insurance_")]) == 5


def test_pdf_without_new_tariff(accounts):
    _, client, _ = accounts
    create(client)
    write(client, ROOT, DATA)
    keep = dict(action="Beibehalten", contract=1, decision="Offen", acceptance="Nicht erforderlich")
    assert write(client, ROOT + "/plans", dict(PLAN, actions=[keep])).status_code == 201
    pdf = client.get(URL + "/plans/1/1/pdf")
    text = " ".join(PdfReader(BytesIO(pdf.data)).pages[0].extract_text().split())
    assert "Beibehalten · 120,12" in text
