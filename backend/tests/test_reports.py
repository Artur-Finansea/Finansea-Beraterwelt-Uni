from io import BytesIO

import pytest
from pypdf import PdfReader

from test_auth import write
from test_customers import accounts, create, edit
from test_scenarios import BASE, pair, plan

PRIVATE = "INTERN-PRUEFVERMERK-748"


def confirm(client, body):
    preview = write(client, BASE+"/preview", body).json
    if preview["status"] == "confirmation_required":
        return dict(body, token=preview["token"], reason=PRIVATE)
    assert preview["status"] == "ok", preview["notices"]
    return body


def pdf_text(client, body):
    result = write(client, BASE+"/pdf", body)
    assert result.status_code == 200 and result.mimetype == "application/pdf"
    assert "no-store" in result.headers["Cache-Control"]
    assert PRIVATE not in result.headers["Content-Disposition"]
    doc = PdfReader(BytesIO(result.data))
    assert PRIVATE not in str(doc.metadata)
    pages = [page.extract_text() for page in doc.pages]
    assert all(f"Seite {i}" in text and "vor Steuern" in text and len(text)>160
               for i, text in enumerate(pages, 1))
    return " ".join(" ".join(pages).split())


@pytest.mark.parametrize("rate,beta,markets,expected", [
    ("125", "0", [], ["36.000 €", "45.000 €", "9.000 €"]),
    ("100", "0", [], ["36.000 €", "Kapitalverläufe decken sich"]),
    ("100", "2", [], ["35.280 €", "720 €", "24 €"]),
    ("100", "2", ["6"], ["97.451,30 €", "95.502,27 €", "1.949,03 €", "720 €"]),
])
def test_three_outputs(accounts, rate, beta, markets, expected):
    _, a, _ = accounts
    create(a)
    body = pair(rate=rate, beta=beta)
    body["products"][0]["source"] = PRIVATE
    body = dict(confirm(a, body), release=True, rates=markets)
    view = write(a, BASE+"/present", body).json
    assert view == write(a, BASE+"/report", body).json
    assert view["results"] == write(a, BASE+"/preview", body).json["results"]
    assert PRIVATE not in str(view) and "reason" not in view
    text = pdf_text(a, body)
    assert PRIVATE not in text
    for value in expected:
        assert value in text
    if markets:
        result = view["scenarios"][0]["results"][1]
        assert result["closing"] == "95502.27" and result["costs"] == "720.00"
        assert result["endDiff"] == "-1949.03"
        assert all(y["internal"] == "24.00" for y in view["products"][1]["years"])
    if rate == "125":
        assert "bestätigte Unterschiede" in text
        assert all(p["gain"] == "0.00" for p in view["products"])


def test_version_and_permissions(accounts):
    admin, a, b = accounts
    create(a)
    row = write(a, BASE, pair()).json
    path = BASE+"/"+row["id"]
    body = dict(id=row["id"], revision=1, release=True, rates=["6", "-1"])
    for suffix in ["/report", "/present", "/pdf"]:
        url = BASE+suffix
        assert a.post("/api/"+url, json=body).status_code == 403
        assert write(b, url, body).status_code == 404
        assert write(admin, url, body).status_code == 404
        assert write(a, url, dict(body, products=pair(beta="1")["products"])).status_code == 409
        assert write(a, url, body).status_code == 200
    assert a.get("/api/"+path).json["data"] == row["data"]
    assert write(a, path, dict(pair(beta="2"), revision=1, closed=True), "PUT").status_code == 201
    assert write(a, BASE+"/pdf", body).status_code == 409
    assert "Historisch" in pdf_text(a, dict(body, historical=True))
    assert "35.280 €" in pdf_text(a, dict(body, revision=2))
    edit(admin, 1, advisor_id=3)
    for client in (a, b):
        assert write(client, BASE+"/pdf", dict(body, historical=True)).status_code == 404


def test_block_incomplete_or_unconfirmed(accounts):
    _, a, _ = accounts
    create(a)
    for suffix in ["/present", "/pdf"]:
        for body in [pair(), dict(pair(beta=""), release=True), dict(pair(rate="125"), release=True),
                     dict(pair(), release=True, selection=[1, 0]), dict(pair(), release=True, rates=["1"]*3),
                     dict(pair(), release=True, rates=["-110"]), dict(pair(), release=True, rates=[5])]:
            assert write(a, BASE+suffix, body).status_code == 400
    edit(a, 1, is_archived=True)
    assert write(a, BASE+"/pdf", dict(pair(), release=True)).status_code == 409


def test_partial_years_and_missing_yield(accounts):
    _, a, _ = accounts
    create(a)
    data = pair(rate="0", months="14", duration="14", timing="early", basis="net")
    body = dict(confirm(a, data), release=True)
    v = write(a, BASE+"/present", body).json["products"][1]
    assert v["endDiff"] is None and v["annual"] is None and v["costs"] is None
    assert v["years"][-1]["month"] == 14 and len(v["years"]) == 2
    text = pdf_text(a, body)
    assert "anderer Zeitraum" in text and "enthalten" in text and "1 J. 2 Mon." in text


@pytest.mark.parametrize("count", [2, 3, 4, 5])
def test_variants_and_selection(accounts, count):
    _, a, _ = accounts
    create(a)
    plans = [dict(plan(), name=str(i)+"Musterprodukt"*10, market="-2", fee="20") for i in range(count)]
    body = dict(products=plans, release=True)
    view = write(a, BASE+"/present", body).json
    assert len(view["products"]) == count
    for v in view["products"]:
        assert v["external"] == "20.00" and v["gain"].startswith("-")
    assert plans[-1]["name"] in "".join(pdf_text(a, body).split())
    selected = dict(body, selection=[0, count-1])
    assert len(write(a, BASE+"/present", selected).json["products"]) == 2
    assert f"von {count} Varianten" in pdf_text(a, selected)


def test_cost_effect_from_same_contract_and_reset(accounts):
    _, a, _ = accounts
    create(a)
    saved = write(a, BASE, pair(beta="2")).json
    body = dict(id=saved["id"], revision=1, release=True)
    original = write(a, BASE+"/report", body).json
    assert original["products"][1]["effect"]["compound"] == "0.00"
    live = dict(body, simulation=[{"market": "6"}]*2)
    d = write(a, BASE+"/report", live).json
    assert d == write(a, BASE+"/present", live).json
    assert d["products"][1]["effect"] == dict(without="97451.30", removed="720.00",
        compound="1229.03", impact="1949.03", partial=False)
    assert d["products"][1]["years"][-1]["without"] == "97451.30"
    assert d["products"][0]["effect"]["impact"] == "0.00"
    optional = write(a, BASE+"/report", dict(body, rates=["6"])).json
    assert optional["scenarios"][0]["results"][1]["effect"] == d["products"][1]["effect"]
    text = pdf_text(a, live)
    assert all(v in text for v in ("1.229,03 €", "1.949,03 €", "720 €", "95.502,27 €", "Simulation"))
    e = write(a, BASE+"/report", dict(body, simulation=[dict(market="6", inflation="2")]*2)).json
    for before, after in zip(d["products"], e["products"]):
        assert before["closing"] == after["closing"]
        assert float(after["real"]) < float(before["real"])
    assert write(a, BASE+"/report", body).json == original
    assert write(a, BASE, live).status_code == 400
    assert a.get("/api/"+BASE+"/"+saved["id"]).json["revision"] == 1


def test_live_confirmation_bound_to_changes_and_owner(accounts):
    admin, a, b = accounts
    create(a)
    saved = write(a, BASE, pair()).json
    req = dict(id=saved["id"], revision=1, simulation=[{}, dict(rate="125")])
    check = write(a, BASE+"/report", req).json
    assert check["status"] == "confirmation_required" and "results" not in check
    assert any(n["delta"] == "9000.00" for n in check["notices"])
    confirmed = dict(req, simulationToken=check["token"], simulationReason=PRIVATE, release=True)
    v = write(a, BASE+"/present", confirmed).json
    assert v["products"][1]["closing"] == "45000.00"
    assert PRIVATE not in str(v) and "jeden Monat 25 € mehr" in v["sections"][3]["text"]
    assert write(a, BASE+"/present", dict(confirmed, release=False)).status_code == 400
    stale = dict(confirmed, simulation=[{}, dict(rate="130")])
    assert write(a, BASE+"/report", stale).json["status"] == "confirmation_required"
    for suffix in ["/present", "/pdf"]:
        path = BASE+suffix
        assert write(a, path, stale).status_code == 409
        assert a.post("/api/"+path, json=confirmed).status_code == 403
        assert write(b, path, confirmed).status_code == 404
        assert write(admin, path, confirmed).status_code == 404
    assert write(a, BASE+"/"+saved["id"], dict(pair(), revision=1), "PUT").status_code == 201
    assert write(a, BASE+"/present", confirmed).status_code == 409


@pytest.mark.parametrize("market", ["-3", "0", "6"])
def test_negative_and_zero_growth_with_external_fees(accounts, market):
    from decimal import Decimal
    _, a, _ = accounts
    create(a)
    data = pair(beta="2", fee="120", service="1")
    for p in data["products"]:
        p["market"] = market
    v = write(a, BASE+"/report", confirm(a, data)).json
    b = v["products"][1]
    effect = b["effect"]
    assert b["external"] == "480.00" and effect["removed"] == "720.00"
    assert Decimal(effect["compound"]).compare(0) == Decimal(market).compare(0)
    assert Decimal(effect["impact"]) == Decimal(effect["compound"]) + 720
    assert effect["without"] == v["products"][0]["closing"]
    if market == "-3":
        assert "negativer" in v["sections"][2]["text"]


def test_existing_plan_and_financing_are_preserved(accounts):
    _, a, _ = accounts
    create(a)
    data = pair()
    for p in data["products"]:
        p.update(mode="Bestand", asof="2026-12-22", initial="2000", transfer="1800",
                 plan="1:100; 2:100", first="13", basis="net", financing="Ja",
                 fee="130", term="12", principal="10", interest="1", fees="0", settlement="10")
    for change in (dict(initial="1000"), dict(months="120"), dict(rate="30"), dict(plan="0")):
        assert write(a, BASE+"/report", dict(data, simulation=[change, {}])).status_code == 400
    v = write(a, BASE+"/report", dict(data, simulation=[{"inflation":"1"}]*2)).json
    p = v["products"][1]
    assert p["start"] == "22.12.2026" and p["external"] == "132.00"
    assert p["effect"]["partial"] and p["effect"]["impact"] == "200.00"
    assert p["gain"] == "-342.00" and p["costs"] is None
    assert "nicht isolierbar" in v["sections"][2]["text"]


def test_change_term_and_different_dates(accounts):
    _, a, _ = accounts
    create(a)
    both = write(a, BASE+"/report", dict(pair(), simulation=[dict(months="240")]*2)).json
    assert all(p["closing"] == "24000.00" for p in both["products"])
    data = dict(pair(), simulation=[{}, dict(months="240")])
    first = write(a, BASE+"/report", data).json
    view = write(a, BASE+"/report", dict(data, simulationReason=PRIVATE, simulationToken=first["token"])).json
    assert view["products"][1]["endDiff"] is None
    assert "unterschiedliche Zeiträume" in view["sections"][3]["text"]
    for change in (dict(months="1201"), dict(market="-100"), dict(rate=""), dict(rate="0.001")):
        r = write(a, BASE+"/report", dict(pair(), simulation=[change, {}])).json
        assert r["status"] in ("error", "incomplete") and "results" not in r


def test_nonuniform_plans_do_not_imply_monthly_gap(accounts):
    _, a, _ = accounts
    create(a)
    body = confirm(a, pair(rate="125", dynamic="1", extras="36:200"))
    v = write(a, BASE+"/report", body).json
    assert "jeden Monat" not in v["sections"][0]["text"]
    assert "anfangs" in v["products"][1]["rate"]
    assert v["sections"][2]["knownZero"]
    assert len(v["sections"][2]["zero"]) == 8
    assert write(a, BASE+"/report", dict(pair(beta=""), simulation=[{},dict(rate="40")])).status_code == 400


def test_temporary_confirmation_expires(accounts, monkeypatch):
    from itsdangerous import TimestampSigner, URLSafeTimedSerializer
    from time import time
    _, a, _ = accounts
    create(a)
    case = dict(pair(), simulation=[{}, dict(rate="125")])
    # Nur die Testbestätigung zurückdatieren. Die angemeldete Sitzung bleibt aktuell.
    signer = URLSafeTimedSerializer(a.application.secret_key, salt="retirement-simulation")
    original = write(a, BASE+"/report", case).json["token"]
    fingerprint = signer.loads(original)
    with monkeypatch.context() as clock:
        clock.setattr(TimestampSigner, "get_timestamp", lambda self: int(time())-901)
        token = signer.dumps(fingerprint)
    confirmed = dict(case, release=True, simulationToken=token, simulationReason=PRIVATE)
    assert write(a, BASE+"/pdf", confirmed).status_code == 409
    assert write(a, BASE+"/report", confirmed).json["status"] == "confirmation_required"
