"""Abgeschlossene Dokumente werden ausschließlich als gespeicherte Kopie ausgegeben."""
from base64 import b64encode
from datetime import datetime, timezone
from functools import wraps
from uuid import uuid4

from flask import Blueprint, Response, g, request
from itsdangerous import URLSafeTimedSerializer, BadSignature
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import deferred
from sqlalchemy.orm.exc import StaleDataError

if __package__:
    from .auth import error
    from .document_form import validate, reference
    from .document_pdf import render, euro
    from .meetings import released_answers
else:
    from auth import error
    from document_form import validate, reference
    from document_pdf import render, euro
    from meetings import released_answers


def model(db):
    class Document(db.Model):
        __tablename__ = "advice_documents"
        __table_args__ = (db.UniqueConstraint("number", "version"),)
        id = db.Column(db.Integer, primary_key=True)
        number = db.Column(db.String(20), nullable=False)
        version = db.Column(db.Integer, nullable=False)
        previous = db.Column(db.ForeignKey("advice_documents.id"), unique=True)
        customer_id = db.Column(db.ForeignKey("customers.id"), nullable=False, index=True)
        meeting_id = db.Column(db.ForeignKey("consultations.id"), nullable=False)
        author_id = db.Column(db.ForeignKey("users.id"), nullable=False)
        author = db.Column(db.String(150), nullable=False)
        revision = db.Column(db.Integer, nullable=False)
        __mapper_args__ = {"version_id_col": revision}
        payload = db.Column(db.JSON, nullable=False)
        shared = db.Column(db.Boolean, nullable=False, default=False)
        finished = db.Column(db.DateTime)
        pdf = deferred(db.Column(db.LargeBinary))
    return Document


def register(app, db, required, Doc, Customer, Consultation, First, Advice, Contract, Scenario):
    api = Blueprint("documents", __name__, url_prefix="/api/customers/<int:cid>/documents")
    signer = URLSafeTimedSerializer(app.secret_key, salt="document-preview-v1")

    def access(fn):
        @required
        @wraps(fn)
        def checked(cid, did=None):
            if g.user.role != "berater":
                return error("Nur für zuständige Berater.", 403)
            customer = db.session.get(Customer, cid) if cid < 2**63 else None
            if not customer or customer.advisor_id != g.user.id:
                return error("Akte nicht gefunden.", 404)
            g.customer = customer
            doc = None
            if did is not None:
                doc = db.session.get(Doc, did) if did < 2**63 else None
                if not doc or doc.customer_id != cid or not visible(doc):
                    return error("Dokument nicht gefunden.", 404)
            if request.method not in ("GET", "HEAD"):
                if customer.is_archived:
                    return error("Archivierte Akte ist schreibgeschützt.", 409)
                if doc and (type(g.data.get("revision")) is not int or g.data["revision"] != doc.revision):
                    return error("Stand geändert. Dokument erneut öffnen.", 409)
            try:
                return fn(doc)
            except (ValueError, KeyError, TypeError):
                return error("Eingaben oder Quellauswahl ungültig. Bitte Akte und Version prüfen.")
            except (IntegrityError, StaleDataError):
                db.session.rollback()
                return error("Version bereits bearbeitet. Bitte erneut öffnen.", 409)
        return checked

    def visible(doc):
        return doc.author_id == g.user.id or bool(doc.finished and doc.shared)

    def metadata(doc):
        return dict(id=doc.id, number=doc.number, version=doc.version, previous=doc.previous,
                    revision=doc.revision, meeting=doc.meeting_id, author=doc.author,
                    topic=doc.payload["form"]["topic"], day=doc.payload["form"]["day"],
                    finished=doc.finished.isoformat()+"Z" if doc.finished else None,
                    own=doc.author_id == g.user.id, shared=doc.shared)

    def sources():
        cid = g.customer.id
        meetings, contracts, comparisons = [], [], []
        query = (db.select(Consultation, First, Advice)
                 .outerjoin(First, First.consultation_id == Consultation.id)
                 .outerjoin(Advice, Advice.consultation_id == Consultation.id)
                 .where(Consultation.customer_id == cid).order_by(Consultation.meeting_at.desc()))
        for c, first, advice in db.session.execute(query):
            closed = c.status.casefold() == "abgeschlossen"
            public = closed and (first and first.answers.get("share") or advice and advice.fields.get("shared"))
            if c.status.casefold() == "abgebrochen" or (c.advisor_id != g.user.id and not public):
                continue
            goals = released_answers(first).get("goals", "") if first and public else ""
            wish = advice.fields.get("wishes", "") if advice and public else ""
            meetings.append(dict(id=c.id, day=c.meeting_at.date().isoformat(),
                                 start=c.meeting_at.strftime("%H:%M") if c.meeting_at.time().isoformat() != "00:00:00" else "",
                                 type="Erstberatung" if first else "Folgeberatung",
                                 topic=c.subject if c.advisor_id == g.user.id or advice else "Erstgespräch",
                                 kind=advice.kind if advice else c.consultation_type, status=c.status,
                                 goals=goals, wish=wish))
        for c in db.session.scalars(db.select(Contract).filter_by(customer_id=cid)):
            if c.fields.get("status") in ("Beendet", "Gekündigt"):
                continue
            contracts.append(dict(id=c.id, revision=c.revision, sector=c.fields["sector"],
                                  company=c.fields["company"], tariff=c.fields.get("tariff", ""),
                                  benefits=[b.label+" · "+b.value for b in c.benefits]))
        # Kein dauerhaftes Freigabefeld in 008.2. Nur eigene abgeschlossene
        # Vergleiche anbieten. Die Auswahl gibt einzelne Werte für dieses Dokument frei.
        for r in db.session.scalars(db.select(Scenario).filter_by(customer_id=cid, author_id=g.user.id)):
            if not r.payload.get("closed") or r.payload["status"] != "ok":
                continue
            for i, result in enumerate(r.payload["results"]):
                comparisons.append(dict(key=f"{r.id}/{i}", reference=f"Vergleich {r.id} · V{r.version}",
                                        name=r.payload["products"][i]["name"],
                                        closing=euro(result["closing"]), paid=euro(result["paid"])))
        c = g.customer
        address = " ".join(x for x in (c.street, c.house_number, c.postal_code, c.city) if x)
        return dict(meetings=meetings, contracts=contracts, comparisons=comparisons,
                    profile=dict(customer=c.first_name+" "+c.last_name, address=address,
                                 customerEmail=c.email or "", advisor=g.user.full_name,
                                 advisorEmail=g.user.email))

    @api.get("/sources")
    @access
    def options(_):
        return sources()

    @api.get("")
    @access
    def listing(_):
        items = db.session.scalars(db.select(Doc).filter_by(customer_id=g.customer.id).order_by(Doc.id.desc()))
        return dict(rows=[metadata(d) for d in items if visible(d)])

    @api.get("/<int:did>")
    @access
    def detail(doc):
        return dict(**metadata(doc), **doc.payload)

    @api.post("")
    @api.put("/<int:did>")
    @access
    def save(doc):
        if doc and doc.finished:
            return error("Endfassung ist schreibgeschützt.", 409)
        allowed = {"meeting", "form"} | ({"revision"} if doc else set())
        if set(g.data) != allowed:
            raise ValueError
        choices = sources()
        mid = g.data["meeting"]
        reference(mid, {m["id"]: m for m in choices["meetings"]})
        payload, issues = validate(g.data["form"], choices)
        if not doc:
            doc = Doc(customer_id=g.customer.id, author_id=g.user.id, author=g.user.full_name,
                      number="BD-"+uuid4().hex[:12].upper(), version=1)
            db.session.add(doc)
        doc.meeting_id, doc.payload = mid, payload
        db.session.commit()
        return dict(**metadata(doc), **doc.payload, issues=issues)

    @api.post("/<int:did>/correct")
    @access
    def correct(doc):
        if not doc.finished or doc.author_id != g.user.id or set(g.data) != {"revision"}:
            return error("Keine Korrektur möglich.", 409)
        if db.session.scalar(db.select(Doc.id).filter_by(previous=doc.id)):
            return error("Eine Folgeversion liegt bereits vor.", 409)
        child = Doc(number=doc.number, version=doc.version+1, previous=doc.id, customer_id=doc.customer_id,
                    author_id=g.user.id, author=g.user.full_name, meeting_id=doc.meeting_id, payload=doc.payload)
        db.session.add(child)
        db.session.commit()
        return dict(**metadata(child), **child.payload), 201

    @api.post("/<int:did>/preview")
    @api.post("/<int:did>/finalize")
    @access
    def produce(doc):
        final = request.path.endswith("/finalize")
        if doc.finished:
            return error("Endfassung ist schreibgeschützt.", 409)
        context = [doc.id, doc.revision, doc.customer_id, g.user.id]
        choices = sources()
        reference(doc.meeting_id, {m["id"]: m for m in choices["meetings"]})
        payload, issues = validate(doc.payload["form"], choices)
        if payload != doc.payload:
            return error("Quellen geändert. Bitte neu prüfen.", 409)
        if final:
            if (issues or set(g.data) != {"revision", "confirm", "preview", "shared"}
                    or g.data["confirm"] is not True or type(g.data["shared"]) is not bool):
                return error("Alle Angaben prüfen und Abschluss bestätigen.")
            try:
                if not isinstance(g.data["preview"], str) or signer.loads(g.data["preview"], max_age=1800) != context:
                    raise ValueError
            except (BadSignature, ValueError):
                return error("Aktuelle PDF-Vorschau erforderlich.", 409)
        elif set(g.data) != {"revision"}:
            raise ValueError
        when = datetime.now(timezone.utc).replace(tzinfo=None) if final else None
        try:
            content = render(doc, when)
            if not content.startswith(b"%PDF-") or not content.rstrip().endswith(b"%%EOF"):
                raise ValueError
        except Exception:
            db.session.rollback()
            return error("PDF konnte nicht erstellt werden. Entwurf bleibt erhalten.", 500)
        if not final:
            return dict(pdf=b64encode(content).decode(), issues=issues,
                        preview=signer.dumps(context) if not issues else None)
        doc.finished, doc.shared, doc.pdf = when, g.data["shared"], content
        db.session.commit()
        return metadata(doc)

    @api.get("/<int:did>/pdf")
    @access
    def download(doc):
        if not doc.finished:
            return error("Bitte zuerst finalisieren.", 409)
        name = f"{doc.number}-V{doc.version}.pdf"
        return Response(doc.pdf, mimetype="application/pdf", headers={
            "Content-Disposition": f'attachment; filename="{name}"', "X-Content-Type-Options": "nosniff"})

    app.register_blueprint(api)
