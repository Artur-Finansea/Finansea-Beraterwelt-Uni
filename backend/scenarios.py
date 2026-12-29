"""Private Vorlagen und fortlaufende, unveränderliche Vergleichsstände."""
import hashlib
import json
from uuid import uuid4

from flask import Response, Blueprint, g, jsonify, request
from itsdangerous import URLSafeSerializer, URLSafeTimedSerializer, BadSignature
from sqlalchemy.exc import IntegrityError

if __package__:
    from .auth import error
    from .retirement import VERSION, web
    from .retirement.report import report
    from .retirement.whatif import adjusted
    from .retirement.pdf import render
else:
    from auth import error
    from retirement import VERSION, web
    from retirement.report import report
    from retirement.whatif import adjusted
    from retirement.pdf import render


def register_scenarios(app, db, Customer, Revision, Template, required):
    api = Blueprint("scenarios", __name__, url_prefix="/api/customers/<int:cid>/scenarios")
    signer = URLSafeSerializer(app.secret_key, salt="retirement-preview")

    live_signer = URLSafeTimedSerializer(app.secret_key, salt="retirement-simulation")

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

    def calculate(cid, data=None, context=None):
        if data is None:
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
            expected = fingerprint(cid, [context, result] if context else result)
            check = live_signer if context else signer
            try:
                accepted = data.get("token") and check.loads(
                    data["token"], **({"max_age": 900} if context else {})) == expected
            except BadSignature:
                if not context:
                    raise
                accepted = False
            if not accepted:
                return dict(result, token=check.dumps(expected))
            reason = data.get("reason")
            if not isinstance(reason, str) or "\x00" in reason:
                raise ValueError
            reason.encode()
            confirmation = comparison.confirm(reason)
            comparison = web.compare(comparison.inputs, confirmation)
            result.update(status=comparison.status, reason=reason, confirmed_by=g.user.id)
        if comparison.status == "ok":
            result["results"] = [web.summary(r) for r in comparison.results]
            result["details"] = [web.details(r) for r in comparison.results]
        return result

    @api.post("/preview")
    @access
    def preview(cid):
        with web.arithmetic():
            return jsonify(calculate(cid))

    @api.post("/report")
    @api.post("/present")
    @api.post("/pdf")
    @access
    def output(cid):
        mode = request.path.rsplit("/", 1)[-1]
        data = g.data
        if mode != "report" and data.get("release") is not True:
            return error("Ergebnis zuerst prüfen und freigeben.")
        version = stamp = None
        historical = data.get("historical") is True
        with web.arithmetic():
            if "id" in data or "revision" in data:
                version = data.get("revision")
                if not isinstance(data.get("id"), str) or type(version) is not int or not 1 <= version < 10**8:
                    raise ValueError
                stmt = query(cid).where(Revision.group_id == data["id"], Revision.author_id == g.user.id)
                latest = db.session.scalar(stmt.limit(1))
                if not latest:
                    return error("Vergleich nicht gefunden.", 404)
                if version != latest.version and not historical:
                    return error("Neuere Version vorhanden. Bitte erneut öffnen.", 409)
                row = db.session.scalar(stmt.where(Revision.version == version))
                if not row:
                    return error("Version nicht gefunden.", 404)
                result = row.payload
                stamp = row.created_at.date().isoformat()
                if "products" in data and data["products"] != result["products"]:
                    return error("Eingaben geändert. Bitte den aktuellen Stand prüfen.", 409)
            else:
                result = calculate(cid)
            if result["model"] != VERSION:
                return error("Dieser Modellstand kann nicht erneut ausgegeben werden.", 409)
            if result["status"] != "ok":
                return error("Ergebnis zuerst prüfen und Abweichungen bestätigen.")
            temporary = "simulation" in data
            if temporary:
                changes = data["simulation"]
                # Basis und Revision wurden wie für eine normale Ausgabe geprüft.
                # Mit der Simulation ändert sich auch der Bestätigungskontext.
                context = ["simulation", data.get("id"), version, result["products"], changes]
                preview = calculate(cid, dict(products=adjusted(result["products"], changes),
                                               token=data.get("simulationToken", ""),
                                               reason=data.get("simulationReason")), context)
                if preview["status"] != "ok":
                    if mode != "report":
                        return error("Simulation erneut prüfen und Unterschiede bestätigen.", 409)
                    return jsonify(status=preview["status"], notices=preview["notices"],
                                   token=preview.get("token"))
                result = preview
            try:
                view = report(result, data.get("selection"), data.get("rates", []), version, stamp, historical)
                if temporary:
                    view["state"] = "Simulation · ungespeichert" + (
                        f" · {'historische ' if historical else ''}Basis V{version}" if version else "")
            except (ValueError, ArithmeticError):
                return error("Auswahl oder Marktrendite prüfen. Das Szenario ist nicht berechenbar.")
        if mode == "pdf":
            return Response(render(view), mimetype="application/pdf", headers={
                "Content-Disposition": 'attachment; filename="Finansea-Vorsorgevergleich.pdf"',
                "Cache-Control": "private, no-store"})
        return jsonify(view)

    @api.post("")
    @api.put("/<string:key>")
    @access
    def save(cid, key=None):
        if "simulation" in g.data:
            return error("Simulationen sind temporär.")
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
