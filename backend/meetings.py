"""Erstgespräche. Beträge in Euro, Termine als lokale Kalenderangaben."""
import re
from datetime import date, datetime, timezone

from flask import Blueprint, g, jsonify, request
from sqlalchemy.orm.exc import StaleDataError

if __package__:
    from .auth import error
else:
    from auth import error

MODEL = {"year": 2026, "average": 51944, "ceiling": 101400, "point": 42.52}
COSTS = "housing living mobility leisure insurance loans otherCosts".split()
NUMBERS = set(COSTS + "net gross salaries other assets debts replacement target covered wish years horizon inflation extra".split())
TEXT = set("work personal changes experience expectations goals security existing review agreement concerns notes".split())
SHARED = {"goals", "expectations", "security", "existing", "review", "agreement", "decision",
          "deadline", "followup", "documents", "house"}
LEVELS = {"liability", "medical", "income", "reserve", "pension", "care", "capital", "dreams"}
STATES = ("Noch nicht besprochen", "Zu prüfen", "Bereits abgedeckt", "Nicht relevant")
DOCUMENTS = {"policies", "pension", "pay", "loans", "company"}
LIMITS = {"salaries": (1, 24), "replacement": (0, 100), "years": (0, 65),
          "horizon": (0, 80), "inflation": (0, 15)}
DEFAULTS = dict(salaries="12", replacement="79", inflation="2.5", step=0)


def calculate(data):
    n = {key: float(data.get(key) or 0) for key in NUMBERS}
    net = n["net"] * n["salaries"] / 12
    income = net + n["other"]
    costs = sum(n[k] for k in COSTS)
    substitute = net * n["replacement"] / 100
    points = min(n["gross"] * n["salaries"], MODEL["ceiling"]) / MODEL["average"]
    pension = points * n["years"] * MODEL["point"]
    factor = (1 + n["inflation"] / 100) ** n["horizon"]
    return dict(model=MODEL, net=net, income=income, costs=costs, surplus=income-costs,
                wealth=n["assets"]-n["debts"], substitute=substitute, loss=net-substitute,
                shortfall=max(0, costs-substitute-n["other"]),
                protection=max(0, n["target"]-n["covered"]), points=points,
                pension=pension, basket=100*factor, purchasing=100/factor,
                future=n["wish"]*factor, gap=max(0, n["wish"]-pension-n["extra"]))


def selection(value, allowed):
    return (isinstance(value, list) and all(isinstance(k, str) and k in allowed for k in value)
            and len(value) == len(set(value)))


def validate(data, final):
    if not isinstance(data, dict) or data.keys() - (TEXT | NUMBERS | SHARED | {"step", "share"}):
        raise ValueError
    for key in TEXT & data.keys():
        value = data[key]
        if not isinstance(value, str) or len(value) > 800 or "\x00" in value:
            raise ValueError
        value.encode("utf8")
    for key in NUMBERS & data.keys():
        raw = data[key]
        if raw == "" and key not in LIMITS:
            continue
        low, high = LIMITS.get(key, (0, 100000000))
        if (not isinstance(raw, str) or not re.fullmatch(r"[0-9]{1,9}(?:[.][0-9]{1,2})?", raw)
                or not low <= float(raw) <= high
                or key in ("years", "horizon") and not float(raw).is_integer()):
            raise ValueError
    if type(data["step"]) is not int or not 0 <= data["step"] < 10:
        raise ValueError
    house = data.get("house", {})
    if not isinstance(house, dict) or house.keys() - LEVELS or any(v not in STATES for v in house.values()):
        raise ValueError
    if not selection(data.get("documents", []), DOCUMENTS) or not selection(data.get("share", []), SHARED | {"numbers"}):
        raise ValueError
    if data.get("decision", "") not in ("", "Ja", "Nein", "Noch offen"):
        raise ValueError
    deadline, follow = data.get("deadline", ""), data.get("followup", "")
    if deadline != "" and date.fromisoformat(deadline).isoformat() != deadline:
        raise ValueError
    if follow != "" and datetime.fromisoformat(follow).isoformat(timespec="minutes") != follow:
        raise ValueError
    if final and deadline and follow and deadline >= follow[:10]:
        raise ValueError("Der Folgetermin muss nach dem Tag der Unterlagenfrist liegen.")


def released_answers(item):
    keys = set(item.answers.get("share", []))
    fields = (keys & SHARED) | (NUMBERS if "numbers" in keys else set())
    return {k: item.answers[k] for k in fields if k in item.answers}


def register_meetings(app, db, Customer, Consultation, FirstMeeting, required):
    api = Blueprint("meetings", __name__, url_prefix="/api/customers/<int:cid>/meetings")

    def visible(cid):
        return db.select(FirstMeeting).join(Consultation).where(
            Consultation.customer_id == cid, Consultation.consultation_type == "Erstgespräch")

    def private(item):
        return g.user.role == "admin" or item.consultation.advisor_id == g.user.id

    def allowed(item):
        return private(item) or (item.consultation.status == "Abgeschlossen" and item.answers.get("share"))

    def serialize(item, brief=False):
        c = item.consultation
        full = private(item)
        out = dict(id=c.id, author=c.advisor.full_name, author_id=c.advisor_id,
                   date=c.meeting_at.date().isoformat(), status=c.status, restricted=not full,
                   created=c.created_at.isoformat(), updated=item.updated_at.isoformat())
        if not brief:
            keys = set(item.answers.get("share", []))
            if full:
                out.update(answers=item.answers, revision=item.revision, results=item.results)
            else:
                out["answers"] = released_answers(item)
                if "numbers" in keys:
                    out["results"] = item.results
        return out

    @api.route("", methods=["GET", "POST"])
    @api.route("/<int:mid>", methods=["GET", "PATCH"])
    @required
    def meetings(cid, mid=None):
        customer = db.session.get(Customer, cid) if cid < 2**63 else None
        if not customer or (g.user.role != "admin" and customer.advisor_id != g.user.id):
            return error("Akte nicht gefunden.", 404)
        if request.method == "GET" and mid is None:
            rows = db.session.scalars(visible(cid).order_by(Consultation.id.desc()))
            return jsonify(meetings=[serialize(row, True) for row in rows if allowed(row)])
        if mid is not None:
            item = db.session.scalar(visible(cid).where(Consultation.id == mid)) if mid < 2**63 else None
            if not item or not allowed(item):
                return error("Gespräch nicht gefunden.", 404)
            if request.method == "GET":
                return jsonify(serialize(item))
            if not private(item) or item.consultation.status != "Entwurf":
                return error("Dieses Gespräch ist schreibgeschützt.", 409)
            if type(g.data.get("revision")) is not int or item.revision != g.data["revision"]:
                return error("Neuere Version vorhanden. Bitte erneut öffnen.", 409)
        if customer.is_archived:
            return error("Bitte zuerst die Akte reaktivieren.", 409)
        if request.method == "POST":
            if g.data.keys() != {"date"}:
                return error("Nur Gesprächsdatum erwartet.")
            c = Consultation(customer=customer, advisor=g.user, consultation_type="Erstgespräch",
                             subject="Erstgespräch", status="Entwurf")
            item = FirstMeeting(consultation=c, answers=DEFAULTS.copy(), results=calculate(DEFAULTS))
        else:
            c = item.consultation
            if g.data.keys() != {"revision", "date", "status", "answers"} or g.data["status"] not in (
                    "Entwurf", "Abgeschlossen", "Abgebrochen"):
                return error("Ungültige Gesprächsdaten.")
            try:
                answers = {**DEFAULTS, **g.data["answers"]}
                validate(answers, g.data["status"] == "Abgeschlossen")
            except (TypeError, ValueError, KeyError) as exc:
                if str(exc).startswith("Der Folgetermin"):
                    return error(str(exc))
                return error("Bitte Zahlen, Termine und Eingaben prüfen.")
            item.answers = answers
            item.results = calculate(answers)
            item.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
            c.status = g.data["status"]
        try:
            day = date.fromisoformat(g.data["date"])
            if day.isoformat() != g.data["date"]:
                raise ValueError
            c.meeting_at = datetime.combine(day, datetime.min.time())
        except (TypeError, ValueError):
            return error("Bitte ein gültiges Gesprächsdatum angeben.")
        db.session.add(item)
        response_code = 201 if mid is None else 200
        try:
            db.session.flush()
            result = serialize(item)
            db.session.commit()
        except StaleDataError:
            db.session.rollback()
            return error("Gespräch wurde zwischenzeitlich geändert.", 409)
        return jsonify(result), response_code

    app.register_blueprint(api)
