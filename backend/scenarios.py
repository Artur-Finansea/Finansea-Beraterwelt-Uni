"""Private Vorlagen und fortlaufende, unveränderliche Vergleichsstände."""
import hashlib
import json
from uuid import uuid4

from flask import Blueprint, g, jsonify, request
from itsdangerous import URLSafeSerializer, BadSignature
from sqlalchemy.exc import IntegrityError

if __package__:
    from .auth import error
    from .retirement import VERSION, web
else:
    from auth import error
    from retirement import VERSION, web


def register_scenarios(app, db, Customer, Revision, Template, required):
    api = Blueprint("scenarios", __name__, url_prefix="/api/customers/<int:cid>/scenarios")
    signer = URLSafeSerializer(app.secret_key, salt="retirement-preview")

    def access(view):
        @required
        def checked(cid, **kwargs):
            customer = db.session.get(Customer, cid) if cid < 2**63 else None
            if not customer or (g.user.role != "admin" and customer.advisor_id != g.user.id):
                return error("Akte nicht gefunden.", 404)
            if customer.is_archived and request.method not in ("GET", "HEAD"):
                return error("Archivierte Akte ist schreibgeschützt.", 409)
            try:
                return view(cid, **kwargs)
            except (ValueError, ArithmeticError, BadSignature):
                return error("Eingaben oder Bestätigung prüfen.")
        checked.__name__ = view.__name__
        return checked

    def query(cid):
        stmt = db.select(Revision).where(Revision.customer_id == cid)
        if g.user.role != "admin":
            stmt = stmt.where(Revision.author_id == g.user.id)
        return stmt.order_by(Revision.id.desc())

    def fingerprint(cid, state):
        raw = json.dumps([cid, g.user.id, state], sort_keys=True).encode()
        return hashlib.sha256(raw).hexdigest()

    def meta(row):
        return dict(id=row.group_id, revision=row.version, updated=row.created_at.isoformat()+"Z",
                    closed=row.payload.get("closed", False), status=row.payload["status"], names=[p.get("name") for p in row.payload["products"]])

    @api.get("")
    @access
    def listing(cid):
        ids = (query(cid).order_by(None).with_only_columns(db.func.max(Revision.id))
               .group_by(Revision.group_id))
        latest = db.session.scalars(query(cid).where(Revision.id.in_(ids)))
        return jsonify(rows=[meta(row) for row in latest])

    @api.get("/<string:key>")
    @access
    def read(cid, key):
        stmt = query(cid).where(Revision.group_id == key)
        if request.args.get("revision"):
            stmt = stmt.where(Revision.version == int(request.args["revision"][:8]))
        row = db.session.scalar(stmt.limit(1))
        if not row:
            return error("Vergleich nicht gefunden.", 404)
        payload = dict(row.payload)
        if payload.get("confirmed_by") == g.user.id and payload["model"] == VERSION:
            state = {k: payload[k] for k in ("products","model","notices")}
            state["status"] = "confirmation_required"
            payload["token"] = signer.dumps(fingerprint(cid, state))
        return jsonify(**meta(row), data=payload, own=row.author_id == g.user.id)

    @api.route("/templates", methods=["GET", "POST"])
    @access
    def templates(cid):
        if request.method == "POST":
            p = web.clean(g.data.get("product"), web.FIELDS)
            values = {k: p.get(k, "") for k in web.TARIFF}
            if not values.get("name") or not values.get("source"):
                return error("Produktname und Beleg sind für eine Vorlage erforderlich.")
            db.session.add(Template(owner_id=g.user.id, fields=values))
            db.session.commit()
        items = db.session.scalars(db.select(Template).where(
            Template.owner_id == g.user.id).order_by(Template.id.desc()))
        return jsonify(items=[t.fields for t in items])

    def calculate(cid):
        data = g.data
        products = data.get("products")
        if not isinstance(products, list) or not 2 <= len(products) <= 5:
            raise ValueError
        products = [web.clean(p, web.FIELDS) for p in products]
        comparison, notices, invalid = web.check(products)
        result = dict(model=VERSION, products=products, notices=notices,
                      status=comparison.status if comparison else ("error" if invalid else "incomplete"))
        if not comparison:
            return result
        if comparison.status == "confirmation_required":
            # Der Browser kann keine eigene Warnliste oder Ergebniswerte vorgeben.
            if not isinstance(data.get("token", ""), str):
                raise ValueError
            expected = fingerprint(cid, result)
            if not data.get("token") or signer.loads(data["token"]) != expected:
                return dict(result, token=signer.dumps(expected))
            reason = data.get("reason")
            if not isinstance(reason, str) or "\x00" in reason:
                raise ValueError
            reason.encode()
            confirmation = comparison.confirm(reason)
            comparison = web.compare(comparison.inputs, confirmation)
            result.update(status=comparison.status, reason=reason, confirmed_by=g.user.id)
        if comparison.status == "ok":
            result["results"] = [web.summary(r) for r in comparison.results]
            if request.endpoint != "scenarios.present":
                result["details"] = [web.details(r) for r in comparison.results]
        return result

    @api.post("/preview")
    @access
    def preview(cid):
        with web.arithmetic():
            return jsonify(calculate(cid))

    @api.post("/present")
    @access
    def present(cid):
        with web.arithmetic():
            result = calculate(cid)
        if result["status"] != "ok" or g.data.get("release") is not True:
            return error("Ergebnis zuerst prüfen und freigeben.")
        keys = "name months duration rate interval timing dynamic lump market basis inflation mode extras".split()
        return jsonify(products=[{k: p.get(k) for k in keys if p["mode"] != "Bestand" or k not in ("rate","dynamic")}
                                 for p in result["products"]],
                       example=any(p["source"] == "Fiktives Beispiel" for p in result["products"]),
                       results=result["results"], notices=result["notices"], model=VERSION)

    @api.post("")
    @api.put("/<string:key>")
    @access
    def save(cid, key=None):
        version = 1
        if key:
            previous = db.session.scalar(query(cid).where(Revision.group_id == key).limit(1))
            if not previous:
                return error("Vergleich nicht gefunden.", 404)
            if previous.author_id != g.user.id or previous.payload.get("closed"):
                return error("Dieser Stand ist schreibgeschützt.", 409)
            if type(g.data.get("revision")) is not int or previous.version != g.data["revision"]:
                return error("Neuere Version vorhanden. Bitte erneut öffnen.", 409)
            version += previous.version
        with web.arithmetic():
            payload = calculate(cid)
        payload.pop("token", None)
        payload["closed"] = g.data.get("closed") is True
        if payload["closed"] and payload["status"] != "ok":
            return error("Abschluss erst nach vollständiger Prüfung möglich.")
        row = Revision(group_id=key or uuid4().hex, version=version, customer_id=cid,
                       author_id=g.user.id, payload=payload)
        db.session.add(row)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return error("Versionskonflikt. Bitte erneut öffnen.", 409)
        return jsonify(**meta(row), data=payload, own=True), 201

    app.register_blueprint(api)
