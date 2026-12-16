"""Gemeinsamer Verlauf für Erstgespräche, Folgeberatungen und Altbestand."""
from datetime import date, datetime, timezone

from flask import Blueprint, g, jsonify, request
from sqlalchemy.orm.exc import StaleDataError

if __package__:
    from .auth import error
    from .meetings import released_answers
else:
    from auth import error
    from meetings import released_answers

KINDS = ("Bestandsaufnahme", "Bedarfsanalyse", "Ergebnisgespräch", "Vertragsberatung",
         "Jahresgespräch", "Sonstiges Kundengespräch")
STATES = ("Geplant", "Entwurf", "Abgeschlossen", "Abgebrochen")
PUBLIC = {"wishes", "sectors", "needs", "recommendations", "reasons", "decisions",
          "questions", "agreements", "followup"}


def clean(value, size=1200):
    if not isinstance(value, str) or len(value) > size or "\x00" in value:
        raise ValueError
    value.encode("utf8")
    return value.strip()


def day(value):
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError
    return parsed


def state_of(c):
    return next((s for s in STATES if s.casefold() == c.status.casefold()), c.status)


def validate(data):
    if data.keys() - (PUBLIC | {"notes", "subject", "shared", "date", "status", "revision"}):
        raise ValueError
    if data["status"] not in STATES or type(data["shared"]) is not bool:
        raise ValueError
    fields = {k: clean(data.get(k, ""), 2500 if k == "wishes" else 1200) for k in PUBLIC}
    if fields["followup"]:
        moment = datetime.fromisoformat(fields["followup"])
        if moment.tzinfo or moment.isoformat(timespec="minutes") != fields["followup"]:
            raise ValueError
    subject = clean(data["subject"], 255)
    if not subject or (fields["recommendations"] and not fields["reasons"] and data["status"] == "Abgeschlossen"):
        raise ValueError
    return datetime.combine(day(data["date"]), datetime.min.time()), subject, clean(data.get("notes", "")), fields


def register_history(app, db, Customer, Consultation, FirstMeeting, Advice, Addendum, required):
    api = Blueprint("history", __name__, url_prefix="/api")

    def query():
        stmt = (db.select(Consultation, FirstMeeting, Advice)
                .join(Customer, Consultation.customer_id == Customer.id)
                .outerjoin(FirstMeeting, FirstMeeting.consultation_id == Consultation.id)
                .outerjoin(Advice, Advice.consultation_id == Consultation.id)
                .options(db.joinedload(Consultation.customer), db.joinedload(Consultation.advisor))
                .order_by(Consultation.meeting_at.desc(), Consultation.id.desc()))
        if g.user.role != "admin":
            stmt = stmt.where(Customer.advisor_id == g.user.id)
        return stmt

    def full(c):
        return g.user.role == "admin" or c.advisor_id == g.user.id

    def allowed(c, first, advice):
        if full(c):
            return True
        if c.status != "Abgeschlossen":
            return False
        return bool((first and first.answers.get("share")) or (advice and advice.fields.get("shared")))

    def find(cid, mid):
        if max(cid, mid) >= 2**63:
            return None
        row = db.session.execute(query().where(Consultation.customer_id == cid, Consultation.id == mid)).first()
        return row if row and allowed(*row) else None

    def source_for(cid):
        # Nur die letzte explizit freigegebene, endgültige Quelle derselben Akte.
        for c, first, _ in db.session.execute(query().where(
                Consultation.customer_id == cid, Consultation.status == "Abgeschlossen",
                FirstMeeting.consultation_id.is_not(None))):
            if first.answers.get("share"):
                return first
        return None

    def describe(c, first, advice, detail=False):
        status = state_of(c)
        person = c.customer
        out = dict(id=c.id, customer_id=person.id, customer=f"{person.first_name} {person.last_name}",
                   number=person.customer_number, archived=person.is_archived,
                   author=c.advisor.full_name, author_id=c.advisor_id, date=c.meeting_at.date().isoformat(),
                   status=status, kind=advice.kind if advice else c.consultation_type,
                   subject=c.subject if full(c) or advice else "Erstgespräch",
                   format="first" if first else "advice" if advice else "legacy",
                   restricted=not full(c))
        if not detail:
            return out
        if full(c):
            out["notes"] = c.notes or ""
        if advice:
            out["fields"] = {k: advice.fields.get(k, "") for k in PUBLIC}
            out["shared"] = advice.fields["shared"]
            out["revision"] = advice.revision
            if advice.source_id and full(c):
                origin = find(person.id, advice.source_id)
                if origin and origin[1]:
                    original, source, _ = origin
                    out["source"] = dict(id=original.id, date=original.meeting_at.date().isoformat(),
                                         answers=released_answers(source))
                    if "numbers" in source.answers["share"]:
                        out["source"]["results"] = source.results
        additions = db.session.scalars(db.select(Addendum).where(
            Addendum.consultation_id == c.id).order_by(Addendum.id))
        out["addenda"] = [dict(id=a.id, author=a.author.full_name, author_id=a.author_id,
                                created=a.created_at.isoformat()+"Z", body=a.body, shared=a.shared)
                           for a in additions if a.shared or g.user.role == "admin" or a.author_id == g.user.id]
        return out

    @api.get("/history")
    @required
    def history():
        args = request.args
        try:
            if set(args) - {"customer_id", "q", "kind", "status", "from", "to"} or any(
                    len(args.getlist(k)) != 1 for k in args):
                raise ValueError
            kind, status = args.get("kind"), args.get("status")
            if (kind and kind not in (*KINDS, "Erstgespräch", "Beratung")) or (status and status not in STATES):
                raise ValueError
            start = day(args["from"]) if args.get("from") else None
            end = day(args["to"]) if args.get("to") else None
            if start and end and start > end:
                raise ValueError
            words = clean(args.get("q", ""), 200).casefold().split()
            stmt = query()
            if "customer_id" in args:
                cid = int(args["customer_id"])
                if not 0 < cid < 2**63:
                    raise ValueError
                stmt = stmt.where(Consultation.customer_id == cid)
        except (ValueError, TypeError):
            return error("Bitte Suchfilter und Zeitraum prüfen.")
        rows = []
        for c, first, advice in db.session.execute(stmt):
            if not allowed(c, first, advice):
                continue
            row = describe(c, first, advice)
            if (kind and row["kind"] != kind) or (status and row["status"] != status):
                continue
            if (start and c.meeting_at.date() < start) or (end and c.meeting_at.date() > end):
                continue
            haystack = " ".join(row[k] for k in ("customer", "number", "subject", "author", "kind")).casefold()
            if all(word in haystack for word in words):
                rows.append(row)
        return jsonify(rows=rows, kinds=KINDS, statuses=STATES)

    @api.post("/customers/<int:cid>/advice")
    @required
    def create(cid):
        customer = db.session.get(Customer, cid) if cid < 2**63 else None
        if not customer or (g.user.role != "admin" and customer.advisor_id != g.user.id):
            return error("Akte nicht gefunden.", 404)
        if customer.is_archived:
            return error("Die Akte ist archiviert.", 409)
        data = g.data
        if (set(data) != {"kind", "date", "subject", "status"} or data["kind"] not in KINDS
                or data["status"] not in ("Geplant", "Entwurf")):
            return error("Gesprächsart und Startstatus prüfen.")
        try:
            subject = clean(data["subject"], 255)
            when = datetime.combine(day(data["date"]), datetime.min.time())
            if not subject:
                raise ValueError
        except (ValueError, TypeError):
            return error("Gültiges Datum und Anlass erforderlich.")
        first = source_for(cid)
        answers = released_answers(first) if first else {}
        wishes = "\n".join(answers[k] for k in ("goals", "expectations", "security") if answers.get(k))
        fields = dict(shared=False, wishes=wishes, needs=answers.get("review", ""),
                      agreements=answers.get("agreement", ""))
        c = Consultation(customer=customer, advisor=g.user, meeting_at=when,
                         consultation_type="Beratung", status=data["status"], subject=subject)
        db.session.add(c)
        db.session.flush()
        advice = Advice(consultation_id=c.id, kind=data["kind"], fields=fields,
                        source_id=first.consultation_id if first else None)
        db.session.add(advice)
        db.session.flush()
        result = describe(c, None, advice, True)
        db.session.commit()
        return jsonify(result), 201

    @api.route("/customers/<int:cid>/history/<int:mid>", methods=["GET", "PATCH"])
    @required
    def detail(cid, mid):
        row = find(cid, mid)
        if not row:
            return error("Gespräch nicht gefunden.", 404)
        c, first, advice = row
        if request.method != "PATCH":
            return jsonify(describe(*row, detail=True))
        if not advice or c.customer.is_archived or not full(c) or c.status not in ("Geplant", "Entwurf"):
            return error("Gespräch ist schreibgeschützt.", 409)
        data = g.data
        if type(data.get("revision")) is not int or data["revision"] != advice.revision:
            return error("Version veraltet. Bitte Gespräch neu öffnen.", 409)
        try:
            # Ausgelassene Felder bei einer Teiländerung unverändert lassen.
            current = dict(advice.fields, subject=c.subject, notes=c.notes or "",
                           date=c.meeting_at.date().isoformat(), status=c.status)
            data = {**current, **data}
            when, subject, notes, fields = validate(data)
        except (KeyError, ValueError, TypeError):
            return error("Datum, Anlass und Eingaben prüfen. Empfehlungen beim Abschluss begründen.")
        c.meeting_at, c.subject, c.notes, c.status = when, subject, notes, data["status"]
        advice.fields = dict(fields, shared=data["shared"])
        advice.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
        try:
            db.session.flush()
            result = describe(c, first, advice, True)
            db.session.commit()
        except StaleDataError:
            db.session.rollback()
            return error("Version veraltet.", 409)
        return jsonify(result)

    @api.post("/customers/<int:cid>/history/<int:mid>/addenda")
    @required
    def addendum(cid, mid):
        row = find(cid, mid)
        if not row:
            return error("Gespräch nicht gefunden.", 404)
        c = row[0]
        if state_of(c) != "Abgeschlossen" or c.customer.is_archived:
            return error("Nur bei abgeschlossenen Gesprächen in aktiven Akten möglich.", 409)
        try:
            body = clean(g.data["body"])
            if not body or set(g.data) != {"body", "shared"} or type(g.data["shared"]) is not bool:
                raise ValueError
        except (ValueError, TypeError, KeyError):
            return error("Bitte Nachtrag und Sichtbarkeit prüfen.")
        db.session.add(Addendum(consultation_id=mid, author_id=g.user.id, body=body, shared=g.data["shared"]))
        db.session.flush()
        result = describe(*row, detail=True)
        db.session.commit()
        return jsonify(result), 201

    app.register_blueprint(api)
