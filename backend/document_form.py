"""Feldliste und Vollständigkeitsprüfung für die Dokumentation."""
import re
from datetime import date

TEXT = set("""customer address customerEmail advisor advisorEmail company status day start end
place type initiator topic wish goals stock needs priority investment horizon recommendation
noReason next net fee replacement""".split())
PRODUCT = set("company tariff number premium period benefit alternatives reason decision deviation grounds next".split())
DECISIONS = ("Zugestimmt", "Abgelehnt", "Abweichend entschieden", "Noch offen")
PERIODS = ("Monatlich", "Vierteljährlich", "Halbjährlich", "Jährlich", "Einmalig")
HINTS = {"net": "Nettopolice", "fee": "Separates Honorar", "replacement": "Umdeckung"}


def fields(obj, allowed):
    if not isinstance(obj, dict) or obj.keys() - allowed:
        raise ValueError


def rows(obj, key, limit):
    items = obj.get(key, [])
    if not isinstance(items, list) or len(items) > limit:
        raise ValueError
    return items


def flag(obj, key):
    value = obj.get(key, False)
    if type(value) is not bool:
        raise ValueError
    return value


def text(value, limit=4000):
    if not isinstance(value, str) or len(value) > limit or re.search(r"[\x00-\x08\x0b-\x1f]", value):
        raise ValueError
    value.encode("utf-8")
    return value.strip()


def reference(key, choices):
    if type(key) is not int or key not in choices:
        raise ValueError
    return choices[key]


def validate(data, sources):
    """Erlaubt unvollständige Entwürfe. Verknüpfungen immer aus der Akte auflösen."""
    fields(data, TEXT | {"people", "contracts", "products", "investmentCase", "comparisons", "given"})
    form = {k: text(data.get(k, "")) for k in TEXT}
    problems = {}

    def need(key, label, values=form, prefix=""):
        if not values[key]:
            problems[prefix + key] = label + " fehlt."

    for key, label in [("customer", "Kundenname"), ("advisor", "Beratername"), ("company", "Firma"),
                       ("status", "Vermittlerstatus"), ("day", "Datum"), ("start", "Beginn"),
                       ("end", "Ende"), ("place", "Ort oder Kanal"), ("type", "Beratungsart"),
                       ("initiator", "Initiator"), ("topic", "Anlass"), ("wish", "Kundenwunsch"),
                       ("stock", "Bestandsangabe"), ("needs", "Bedarf"), ("priority", "Priorität"),
                       ("recommendation", "Art der Empfehlung")]:
        need(key, label)
    for k in ("advisor", "customer", "company", "customerEmail", "advisorEmail", "status", "place", "initiator"):
        form[k] = text(form[k], 200)
    if form["day"] and date.fromisoformat(form["day"]).isoformat() != form["day"]:
        raise ValueError
    for k in ("start", "end"):
        if form[k] and not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", form[k]):
            raise ValueError
    if form["end"] and form["end"] <= form["start"]:
        problems["end"] = "Das Ende muss nach dem Beginn liegen."
    for k, options in [("type", ("Erstberatung", "Folgeberatung")),
                       ("stock", ("Keine Absicherung", "Nicht erhoben", "Verträge ausgewählt")),
                       ("recommendation", ("Mit Empfehlung", "Ohne konkrete Empfehlung"))]:
        if form[k] and form[k] not in options:
            raise ValueError

    form["people"] = []
    for i, person in enumerate(rows(data, "people", 6)):
        fields(person, {"name", "role", "sign"})
        item = {k: text(person.get(k, ""), 120) for k in ("name", "role")}
        item["sign"] = flag(person, "sign")
        for k, label in [("name", "Name"), ("role", "Rolle")]:
            need(k, label, item, f"people.{i}.")
        form["people"].append(item)
    if sum(p["sign"] for p in form["people"]) > 2:
        problems["people"] = "Höchstens zwei zusätzliche Unterzeichnende auswählen."
    form["investmentCase"] = flag(data, "investmentCase")
    if form["investmentCase"]:
        need("investment", "Anlageziel")
        need("horizon", "Zeithorizont")
    else:
        form["investment"] = form["horizon"] = ""

    stock = {r["id"]: r for r in sources["contracts"]}
    form["contracts"], contracts = [], []
    for row in rows(data, "contracts", 40):
        fields(row, {"id", "revision", "service"})
        c = reference(row.get("id"), stock)
        if type(row.get("revision")) is not int or c["revision"] != row["revision"]:
            raise ValueError
        item = dict(id=c["id"], revision=c["revision"], service=text(row.get("service", ""), 650))
        need("service", "Kurzleistung", item, f"stock.{c['id']}.")
        form["contracts"].append(item)
        contracts.append(dict(item, sector=c["sector"], company=c["company"]))
    if len({c["id"] for c in contracts}) != len(contracts) or (contracts and form["stock"] != "Verträge ausgewählt"):
        raise ValueError
    if not contracts and form["stock"] == "Verträge ausgewählt":
        problems["stock"] = "Mindestens einen Vertrag wählen."

    form["products"] = []
    for i, product in enumerate(rows(data, "products", 10)):
        fields(product, PRODUCT)
        p = {k: text(product.get(k, "")) for k in PRODUCT}
        prefix = f"products.{i}."
        for k, label in [("company", "Gesellschaft"), ("tariff", "Tarif"), ("premium", "Beitrag"),
                         ("period", "Zahlweise"), ("benefit", "Leistung"), ("alternatives", "Alternativen"),
                         ("reason", "Individuelle Begründung"), ("decision", "Kundenentscheidung"),
                         ("next", "Nächster Schritt")]:
            need(k, label, p, prefix)
        if p["period"] and p["period"] not in PERIODS or p["decision"] and p["decision"] not in DECISIONS:
            raise ValueError
        if not re.fullmatch(r"[0-9]{1,9}([,.][0-9]{1,2})?", p["premium"]):
            problems[prefix+"premium"] = "Beitrag in Euro mit höchstens zwei Nachkommastellen eintragen."
        if p["decision"] == "Abweichend entschieden":
            need("deviation", "Abweichende Entscheidung", p, prefix)
        else:
            p["deviation"] = ""
        if p["decision"] in ("Abgelehnt", "Abweichend entschieden"):
            need("grounds", "Kundengründe", p, prefix)
        form["products"].append(p)
    if form["recommendation"] == "Mit Empfehlung":
        if not form["products"]:
            problems["recommendation"] = "Mindestens ein Produkt ergänzen."
        form["noReason"] = form["next"] = ""
    elif form["products"]:
        raise ValueError
    elif form["recommendation"]:
        need("noReason", "Grund für den Verzicht")
        need("next", "Nächster Schritt")

    choices = {c["key"]: c for c in sources["comparisons"]}
    keys = rows(data, "comparisons", 10)
    if any(not isinstance(k, str) or k not in choices for k in keys) or len(set(keys)) != len(keys):
        raise ValueError
    form["comparisons"] = keys
    form["given"] = rows(data, "given", len(HINTS))
    if any(not isinstance(k, str) or k not in HINTS for k in form["given"]):
        raise ValueError
    for k, label in HINTS.items():
        if k in form["given"]:
            need(k, "Hinweis zu " + label)
        else:
            form[k] = ""
    return dict(form=form, contracts=contracts, comparisons=[choices[k] for k in keys]), problems
