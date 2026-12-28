"""Kundenbezogener Bestand, unveränderliche Konzeptversionen und Kundenausgabe."""
from datetime import datetime, timezone
from io import BytesIO
from flask import Blueprint, g, request, send_file
from sqlalchemy.orm.exc import StaleDataError
from sqlalchemy.exc import IntegrityError

if __package__:
    from .auth import error
    from .history import clean, day
    from .insurance_math import ACTIONS, FACTORS, RATINGS, compare, money, rounded
    from .insurance_pdf import render
else:
    from auth import error
    from history import clean, day
    from insurance_math import ACTIONS, FACTORS, RATINGS, compare, money, rounded
    from insurance_pdf import render

PUBLIC = ("sector", "company", "tariff", "premium", "frequency", "start", "source")
PRIVATE = ("number", "holder", "person", "end", "notice", "service", "agreements", "exclusions", "reviewed")
REASONS = ("reason", "advantages", "risks", "conditions")
STATES = ("Aktiv", "Beantragt", "Beitragsfrei", "Gekündigt", "Beendet")
REVIEWS = ("Noch nicht geprüft", "Zu prüfen", "Kein Handlungsbedarf festgestellt",
           "Optimierungsbedarf", "Weitere Unterlagen erforderlich")
DECISIONS = ("Offen", "Angenommen", "Abgelehnt", "Zurückgestellt")
ACCEPTANCE = ("Nicht erforderlich", "Ausstehend", "Bestätigt", "Abgelehnt")


class InputError(ValueError):
    """Nur redaktionell festgelegte Hinweise an den Browser senden."""


def models(db):
    class Contract(db.Model):
        __tablename__ = "insurance_contracts"
        id = db.Column(db.Integer, primary_key=True)
        customer_id = db.Column(db.ForeignKey("customers.id"), nullable=False, index=True)
        author = db.Column(db.ForeignKey("users.id"), nullable=False)
        revision = db.Column(db.Integer, nullable=False)
        __mapper_args__ = {"version_id_col": revision}
        fields = db.Column(db.JSON, nullable=False)
        notes = db.Column(db.JSON, nullable=False, default=dict)
        benefits = db.relationship("Benefit", cascade="all, delete-orphan", order_by="Benefit.id")

    class Benefit(db.Model):
        __tablename__ = "insurance_benefits"
        id = db.Column(db.Integer, primary_key=True)
        contract_id = db.Column(db.ForeignKey("insurance_contracts.id"), nullable=False)
        label = db.Column(db.String(120), nullable=False)
        value = db.Column(db.Text, nullable=False)

    class Plan(db.Model):
        __tablename__ = "insurance_plans"
        id = db.Column(db.Integer, primary_key=True)
        customer_id = db.Column(db.ForeignKey("customers.id"), nullable=False, index=True)
        author = db.Column(db.ForeignKey("users.id"), nullable=False)
        revision = db.Column(db.Integer, nullable=False)
        __mapper_args__ = {"version_id_col": revision}
        closed = db.Column(db.Boolean, nullable=False, default=False)
        versions = db.relationship("PlanVersion", order_by="PlanVersion.number")

    class PlanVersion(db.Model):
        __tablename__ = "insurance_versions"
        id = db.Column(db.Integer, primary_key=True)
        plan_id = db.Column(db.ForeignKey("insurance_plans.id"), nullable=False)
        number = db.Column(db.Integer, nullable=False)
        __table_args__ = (db.UniqueConstraint("plan_id", "number"),)
        editor = db.Column(db.ForeignKey("users.id"), nullable=False)
        snapshot = db.Column(db.JSON, nullable=False)
        measures = db.relationship("Measure", order_by="Measure.id")

    class Measure(db.Model):
        __tablename__ = "insurance_measures"
        id = db.Column(db.Integer, primary_key=True)
        version_id = db.Column(db.ForeignKey("insurance_versions.id"), nullable=False)
        contract_id = db.Column(db.ForeignKey("insurance_contracts.id"))
        decision = db.Column(db.String(30), nullable=False)
        fields = db.Column(db.JSON, nullable=False)

    return Contract, Benefit, Plan, PlanVersion, Measure


def choice(data, key, options):
    value = data.get(key, next(iter(options)))
    if not isinstance(value, str) or value not in options:
        raise ValueError
    return value


def text_fields(data, keys):
    return {k: clean(data.get(k, ""), 1200 if k in REASONS + PRIVATE else 150) for k in keys}


def benefits(data, proposal=False):
    items = data.get("features", [])
    if not isinstance(items, list):
        raise ValueError
    result, used = [], set()
    for item in items:
        label = clean(item["label"], 120)
        if not label or label.casefold() in used:
            raise InputError("Leistungsmerkmale eindeutig benennen.")
        used.add(label.casefold())
        entry = dict(label=label, value=clean(item.get("value", ""), 500) or "Unbekannt")
        if proposal:
            entry["rating"] = choice(item, "rating", RATINGS)
            if entry["value"] == "Unbekannt" and entry["rating"] not in ("Unbekannt", "Nicht vergleichbar"):
                raise InputError("Unbekannte Leistungen nicht bewerten.")
        result.append(entry)
    return result


def terms(data):
    fields = text_fields(data, PUBLIC)
    fields["frequency"] = choice(data, "frequency", FACTORS)
    if fields["premium"]:
        try:
            fields["premium"] = rounded(money(fields["premium"]))
        except ValueError as exc:
            raise InputError("Beitrag ab 0 mit höchstens zwei Nachkommastellen eintragen oder leer lassen.") from exc
    if fields["start"]:
        day(fields["start"])
    return fields


def action_data(data, stock):
    action = choice(data, "action", ACTIONS)
    key = data.get("contract")
    if action == "Neu abschließen":
        if key is not None:
            raise ValueError
    elif type(key) is not int or key not in stock:
        raise InputError("Bitte einen Vertrag dieser Akte wählen.")
    fields = terms(data)
    if key:
        fields["sector"] = stock[key]["sector"]
    if not fields["sector"]:
        raise InputError("Sparte fehlt.")
    if action not in ("Wechseln", "Anpassen", "Neu abschließen"):
        if any(fields[k] for k in ("company", "tariff", "start", "premium")) or data.get("features"):
            raise InputError("Für diese Maßnahme sind keine neuen Tarifdaten vorgesehen.")
    acceptance = choice(data, "acceptance", ACCEPTANCE)
    if action in ("Wechseln", "Neu abschließen") and acceptance == "Nicht erforderlich":
        raise InputError("Annahmestand des Versicherers angeben.")
    decision = choice(data, "decision", DECISIONS)
    implemented = clean(data.get("implemented", ""), 10)
    if implemented and (day(implemented) > datetime.now(timezone.utc).date() or decision != "Angenommen"
                        or acceptance in ("Ausstehend", "Abgelehnt")
                        or action not in ("Wechseln", "Anpassen", "Neu abschließen", "Kündigen")):
        raise InputError("Umsetzung nur nach Kundenentscheidung und erforderlicher Annahme bis heute bestätigen.")
    return dict(**fields, **text_fields(data, REASONS), contract=key, action=action,
                decision=decision, acceptance=acceptance, implemented=implemented,
                features=benefits(data, True))


def register_insurance(app, db, Customer, required, tables):
    Contract, Benefit, Plan, Version, Measure = tables
    api = Blueprint("insurance", __name__, url_prefix="/api/customers/<int:cid>/contracts")

    @api.before_request
    @required
    def authorize():
        cid = request.view_args["cid"]
        customer = db.session.get(Customer, cid) if cid < 2**63 else None
        if not customer or (customer.advisor_id != g.user.id and g.user.role != "admin"):
            return error("Akte nicht gefunden.", 404)
        g.customer = customer

    @api.after_request
    def no_cache(response):
        response.headers["Cache-Control"] = "private, no-store"
        return response

    @api.errorhandler(ValueError)
    @api.errorhandler(TypeError)
    @api.errorhandler(KeyError)
    def invalid(exc):
        db.session.rollback()
        if isinstance(exc, InputError):
            return error(str(exc))
        return error("Eingaben prüfen: Sparte, Datum, Beiträge, Maßnahmen und Leistungsmerkmale.")

    @api.errorhandler(StaleDataError)
    @api.errorhandler(IntegrityError)
    def conflict(exc):
        db.session.rollback()
        return error("Stand geändert oder abgeschlossen. Bitte neu laden und vergleichen.", 409)

    def stock():
        return db.session.scalars(db.select(Contract).filter_by(customer_id=g.customer.id)
                                  .order_by(Contract.id).options(db.selectinload(Contract.benefits))).all()

    def public(c):
        return dict(id=c.id, revision=c.revision, **{k: c.fields[k] for k in (*PUBLIC, "status", "review")},
                    features=[dict(label=b.label, value=b.value) for b in c.benefits])

    def identity():
        c = g.customer
        return dict(customer=f"{c.first_name} {c.last_name}", advisor=c.advisor.full_name,
                    created=datetime.now(timezone.utc).isoformat(timespec="seconds"))

    def plans():
        stmt = db.select(Plan).filter_by(customer_id=g.customer.id).order_by(Plan.id.desc())
        if g.user.role != "admin":
            stmt = stmt.where((Plan.author == g.user.id) | Plan.closed)
        candidates = db.session.scalars(stmt.options(db.selectinload(Plan.versions))).all()
        return [p for p in candidates if g.user.role == "admin" or p.author == g.user.id
                or (p.closed and p.versions[-1].snapshot.get("shared") is True)]

    @api.get("")
    def overview(cid):
        records = stock()
        contracts = [dict(public(c), **{k: c.fields[k] for k in PRIVATE},
                          notes=c.notes.get(str(g.user.id), "")) for c in records]
        choices = [dict(id=p.id, revision=p.revision, name=p.versions[-1].snapshot["name"],
                        closed=p.closed) for p in plans()]
        return dict(contracts=contracts, plans=choices, archived=g.customer.is_archived,
                    current=dict(**identity(), **compare([public(c) for c in records], [])),
                    options=dict(states=STATES, reviews=REVIEWS, actions=ACTIONS, decisions=DECISIONS,
                                 ratings=RATINGS, acceptance=ACCEPTANCE, frequencies=list(FACTORS)))

    @api.post("")
    @api.patch("/<int:key>")
    def contract(cid, key=None):
        if g.customer.is_archived:
            return conflict(None)
        data = g.data
        if key is None:
            c = Contract(customer_id=cid, author=g.user.id)
        else:
            c = next((x for x in stock() if x.id == key), None)
            if not c:
                return error("Vertrag nicht gefunden.", 404)
            if type(data.get("revision")) is not int or data["revision"] != c.revision:
                return conflict(None)
            c.revision += 1
        fields = dict(**terms(data), **text_fields(data, PRIVATE),
                      status=choice(data, "status", STATES), review=choice(data, "review", REVIEWS))
        if not fields["sector"] or not fields["company"]:
            return error("Sparte und Versicherer sind erforderlich.")
        for k in ("end", "reviewed"):
            if fields[k]:
                day(fields[k])
        if fields["end"] and fields["end"] < fields["start"]:
            return error("Ablauf liegt vor Beginn.")
        c.fields = fields
        c.notes = {**(c.notes or {}), str(g.user.id): clean(data.get("notes", ""))}
        c.benefits = [Benefit(**f) for f in benefits(data)]
        db.session.add(c)
        db.session.commit()
        return dict(id=c.id, revision=c.revision), 201 if key is None else 200

    @api.post("/preview")
    @api.post("/plans")
    @api.patch("/plans/<int:key>")
    def propose(cid, key=None):
        data = g.data
        preview = request.path.endswith("/preview")
        if g.customer.is_archived:
            return conflict(None)
        if key is None:
            plan = Plan(customer_id=cid, author=g.user.id, revision=1)
        else:
            plan = next((p for p in plans() if p.id == key), None)
            if not plan:
                return error("Konzept nicht gefunden.", 404)
            if plan.closed or type(data.get("revision")) is not int or plan.revision != data["revision"]:
                return conflict(None)
        records = {c.id: public(c) for c in stock()}
        if data.get("basis") != {str(k): v["revision"] for k, v in records.items()}:
            return conflict(None)
        if not isinstance(data["actions"], list) or not all(isinstance(a, dict) for a in data["actions"]):
            raise ValueError
        actions = [action_data(a, records) for a in data["actions"]]
        ids = [a["contract"] for a in actions if a["contract"]]
        if len(set(ids)) != len(ids):
            return error("Nur eine Maßnahme je Vertrag und Konzept.")
        name = clean(data.get("name", ""), 120)
        closed = data.get("closed", False)
        shared = data.get("shared", False)
        if type(closed) is not bool or type(shared) is not bool or (not preview and not name):
            raise ValueError
        if closed and (not actions or any(not a["reason"] for a in actions)):
            return error("Zum Abschluss jede Maßnahme begründen.")
        cost = data.get("cost", "")
        result = dict(**identity(), **compare(list(records.values()), actions), name=name,
                      cost=rounded(money(cost)) if cost else None, next=clean(data.get("next", "")),
                      closed=closed, shared=shared, editor=g.user.full_name)
        if preview:
            return result
        if key is not None:
            plan.revision += 1
        plan.closed = closed
        version = Version(number=plan.revision, snapshot=result, editor=g.user.id)
        for a in actions:
            version.measures.append(Measure(contract_id=a["contract"], decision=a["decision"], fields=a))
        plan.versions.append(version)
        db.session.add(plan)
        db.session.commit()
        return dict(id=plan.id, revision=plan.revision), 201 if key is None else 200

    @api.get("/plans/<int:key>/<int:number>")
    def version(cid, key, number):
        plan = next((p for p in plans() if p.id == key), None)
        if not plan or not 1 <= number <= plan.revision:
            return error("Stand nicht gefunden.", 404)
        if plan.author != g.user.id and g.user.role != "admin" and number != plan.revision:
            return error("Stand nicht freigegeben.", 404)
        v = plan.versions[number-1]
        return dict(view=v.snapshot, actions=[m.fields for m in v.measures],
                    history=plan.author == g.user.id or g.user.role == "admin")

    @api.get("/pdf")
    @api.get("/plans/<int:key>/<int:number>/pdf")
    def pdf(cid, key=None, number=None):
        if key is None:
            view = dict(**identity(), **compare([public(c) for c in stock()], []))
        else:
            saved = version(cid, key, number)
            if not isinstance(saved, dict):
                return saved
            view = saved["view"]
        return send_file(BytesIO(render(view)), mimetype="application/pdf",
                         as_attachment=True, download_name="Finansea-Vergleich.pdf" if key else "Finansea-Bestand.pdf")

    app.register_blueprint(api)
