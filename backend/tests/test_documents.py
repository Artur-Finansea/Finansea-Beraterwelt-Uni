from base64 import b64decode
from io import BytesIO

import pytest
from pypdf import PdfReader

from test_auth import write
from test_customers import accounts, create, edit
from test_history import new, save
from test_meetings import start, change
from test_insurance import DATA, ROOT
from test_scenarios import BASE, pair

PATH = "customers/1/documents"
PRIVATE = "NUR-INTERN-123"
PRODUCT = dict(company="Nordhafen Demo", tariff="Ufer", premium="1200,50", period="Jährlich",
               benefit="Schutz des Hausrats", alternatives="Geringere Deckung",
               reason="Die gewünschte Deckung passt zum Umzug.", decision="Noch offen",
               next="Angebot zu Hause prüfen")
FORM = dict(customer="Jana Müller", advisor="Demo Beratung", company="Beispielbüro",
            status="Fiktiver Makler", day="2026-12-29", start="09:30", end="10:15",
            place="Video", type="Folgeberatung", initiator="Kundin", topic="Umzug",
            wish="Neue Wohnung absichern", stock="Nicht erhoben", needs="Hausrat",
            priority="Schutz bei Einbruch", recommendation="Mit Empfehlung", products=[PRODUCT])


def route(row, suffix=""):
    return PATH + "/" + str(row["id"]) + suffix


def draft(a, form=FORM):
    create(a)
    c = new(a, status="Entwurf").json
    save(a, c, "Abgeschlossen", notes=PRIVATE, wishes="Privater Wunsch")
    res = write(a, PATH, dict(meeting=c["id"], form=form))
    assert res.status_code == 200, res.json
    return res.json


def preview(a, row):
    return write(a, route(row, "/preview"), dict(revision=row["revision"]))


def finish(a, row, shared=False, token=None):
    if token is None:
        token = preview(a, row).json["preview"]
        assert token
    return write(a, route(row, "/finalize"), dict(revision=row["revision"], confirm=True,
                                                  shared=shared, preview=token))


def extract(content):
    reader = PdfReader(BytesIO(content))
    assert not reader.get_fields()
    assert all(p.mediabox.height > p.mediabox.width and not p.get("/Annots") for p in reader.pages)
    pages = [p.extract_text() for p in reader.pages]
    assert all(f"Seite {i}" in s for i, s in enumerate(pages, 1))
    assert PRIVATE not in str(pages)
    return pages


def test_resume_missing_data_and_conflict(accounts):
    _, a, _ = accounts
    d = draft(a, {"topic": "Teilstand"})
    assert "customer" in d["issues"]
    assert a.get("/api/"+route(d)).json["form"]["topic"] == "Teilstand"
    assert preview(a, d).json["preview"] is None
    assert finish(a, d, token="").status_code == 400
    assert a.get("/api/"+route(d,"/pdf")).status_code == 409
    patch = dict(revision=1, form=FORM, meeting=d["meeting"])
    saved = write(a, route(d), patch, "PUT").json
    assert saved["revision"] == 2 and not saved["issues"]
    assert write(a, route(d), patch, "PUT").status_code == 409
    assert preview(a, d).status_code == 409
    old = preview(a, saved).json["preview"]
    updated = write(a, route(d), dict(patch, revision=2, form=dict(FORM, priority="Aktualisiert")), "PUT").json
    assert finish(a, updated, token=old).status_code == 409
    assert finish(a, updated).status_code == 200


def test_multiple_products_snapshot_and_successor(accounts):
    admin, a, _ = accounts
    case = dict(FORM, products=[PRODUCT,dict(PRODUCT, tariff="Hafen", decision="Abgelehnt",
                grounds="Preis zu hoch")], given=["fee"], fee="Honorarmodell erklärt", net=PRIVATE)
    d = draft(a, case)
    proof = preview(a, d).json
    assert "ENTWURF" in extract(b64decode(proof["pdf"]))[0]
    assert write(a, route(d,"/finalize"), dict(revision=1, preview=proof["preview"], confirm=False,
                                                shared=False)).status_code == 400
    done = finish(a, d, token=proof["preview"]).json
    url = "/api/"+route(d,"/pdf")
    file = a.get(url)
    assert file.mimetype == "application/pdf" and "no-store" in file.headers["Cache-Control"]
    assert "attachment" in file.headers["Content-Disposition"]
    pages = extract(file.data)
    content = " ".join(pages)
    for word in ("Noch offen","Abgelehnt","Jana Müller","1.200,50 €","Preis zu hoch","Honorarmodell erklärt"):
        assert word in content
    assert pages[-1].count("Ort, Datum und Unterschrift") == 2
    assert write(a, route(d), dict(revision=done["revision"]), "PUT").status_code == 409
    assert preview(a, done).status_code == 409
    assert edit(admin,1,first_name="Marie").status_code == 200
    child = write(a, route(d,"/correct"), dict(revision=done["revision"])).json
    assert child["number"] == d["number"] and child["version"] == 2 and child["previous"] == d["id"]
    assert write(a, route(d,"/correct"), dict(revision=done["revision"])).status_code == 409
    assert finish(a, child).status_code == 200
    assert a.get(url).data == file.data


def test_entire_access_matrix_and_transfer(accounts):
    admin, a, other = accounts
    d = draft(a)
    private = finish(a, d).json
    shared = finish(a, draft(a), shared=True).json
    open_doc = draft(a)
    assert a.post("/api/"+PATH, json={}).status_code == 403
    assert a.application.test_client().get("/api/"+PATH).status_code == 401
    assert a.get("/api/customers/2/documents/"+str(d["id"])).status_code == 404
    for client, status in [(admin,403),(other,404)]:
        for path in (PATH,PATH+"/sources",route(open_doc),route(shared,"/pdf")):
            assert client.get("/api/"+path).status_code == status
        for path, method in [(PATH,"POST"),(route(open_doc),"PUT"),(route(open_doc,"/preview"),"POST"),
                             (route(open_doc,"/finalize"),"POST"),(route(shared,"/correct"),"POST")]:
            assert write(client, path, dict(revision=1), method).status_code == status
    edit(admin, 1, advisor_id=3)
    assert a.get("/api/"+route(shared,"/pdf")).status_code == 404
    assert preview(a, open_doc).status_code == 404
    assert [r["id"] for r in other.get("/api/"+PATH).json["rows"]] == [shared["id"]]
    assert other.get("/api/"+route(shared,"/pdf")).status_code == 200
    assert write(other,route(shared,"/correct"),dict(revision=shared["revision"])).status_code == 409
    for hidden in [private, open_doc]:
        assert other.get("/api/"+route(hidden)).status_code == 404
        assert other.get("/api/"+route(hidden,"/pdf")).status_code == 404


def test_archived_and_generation_failure(accounts, monkeypatch):
    admin, a, _ = accounts
    d = draft(a)
    token = preview(a,d).json["preview"]
    def broken(*args):
        raise RuntimeError(PRIVATE)
    monkeypatch.setattr("documents.render", broken)
    response = finish(a,d,token=token)
    assert response.status_code == 500 and PRIVATE not in response.text
    assert not a.get("/api/"+route(d)).json["finished"]
    assert a.get("/api/"+route(d,"/pdf")).status_code == 409
    edit(admin,1,is_archived=True)
    assert preview(a,d).status_code == 409
    assert finish(a,d,token=token).status_code == 409


def test_explicit_sources_and_customer_boundary(accounts):
    _, a, _ = accounts
    create(a)
    first = start(a)
    change(a,first,"Abgeschlossen",goals="Rücklagen",share=["goals"],notes=PRIVATE)
    write(a,ROOT,dict(DATA,notes=PRIVATE,service=PRIVATE))
    write(a,BASE,pair())
    write(a,BASE,dict(pair(),closed=True))
    src = a.get("/api/"+PATH+"/sources").json
    assert PRIVATE not in str(src) and len(src["comparisons"]) == 2
    assert src["meetings"][0]["goals"] == "Rücklagen"
    assert "VERTRAULICH" not in str(src)
    contract = dict(id=1, revision=1, service="Schutz bei Sturm")
    form = dict(FORM, stock="Verträge ausgewählt", contracts=[contract],
                comparisons=[src["comparisons"][0]["key"]])
    for invalid in [dict(form, notes=PRIVATE),dict(form, comparisons=["1/0"]),
                    dict(form, contracts=[dict(contract,id=99)])]:
        assert write(a,PATH,dict(meeting=1,form=invalid)).status_code == 400
    create(a)
    assert write(a,"customers/2/documents",dict(meeting=1,form=form)).status_code == 400
    d = write(a,PATH,dict(meeting=1,form=form)).json
    assert finish(a,d).status_code == 200
    url="/api/"+route(d,"/pdf")
    content=a.get(url).data
    pages=extract(content)
    assert "36.000,00 €" in " ".join(pages) and "Schutz bei Sturm" in " ".join(pages)
    assert write(a, ROOT+"/1",dict(DATA,revision=1,company="Geändert"),"PATCH").status_code == 200
    assert a.get(url).data == content


def test_no_recommendation_long_text_and_signers(accounts):
    _, a, _ = accounts
    text = "Küche und Möbel auf mögliche Schäden prüfen. " * 85 + "ENDE DER ANLAGE"
    d = draft(a,dict(FORM, products=[],recommendation="Ohne konkrete Empfehlung",
                     noReason=text,next="Nachfragen",people=[dict(name="Robin",role="Zeuge",sign=True)]))
    assert finish(a,d).status_code == 200
    pages=extract(a.get("/api/"+route(d,"/pdf")).data)
    assert len(pages)>1 and "ENDE DER ANLAGE" in " ".join(pages)
    assert pages[-1].count("Ort, Datum und Unterschrift")==3


@pytest.mark.parametrize("bad,key", [({"decision":""},"decision"),({"decision":"Abgelehnt"},"grounds"),
                                    ({"decision":"Abweichend entschieden"},"deviation"),({"premium":"-3"},"premium")])
def test_incomplete_decision(accounts,bad,key):
    _, a, _ = accounts
    d=draft(a,dict(FORM,products=[dict(PRODUCT,**bad)]))
    assert "products.0."+key in d["issues"]
    assert finish(a,d,token="none").status_code==400
