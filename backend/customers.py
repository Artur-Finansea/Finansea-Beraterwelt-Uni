"""Kundenakten und additive Erweiterung des SQLite-Schemas aus Auftrag 005."""
import re
from datetime import date, datetime, timezone

import click
from flask import Blueprint, g, jsonify, request
from sqlalchemy import inspect
from sqlalchemy.schema import CreateColumn

if __package__:
    from .auth import error, normalize_email
else:
    from auth import error, normalize_email


TEXT_FIELDS = {
    "first_name": 100, "last_name": 100, "salutation": 20, "email": 255,
    "phone": 50, "mobile": 50, "street": 150, "house_number": 20,
    "postal_code": 5, "city": 100,
}


def migrate_customers(db, Customer):
    """Ergänzt nur die neuen, fest definierten Spalten. Keine Tabellenkopie."""
    with db.engine.begin() as conn:
        if not inspect(conn).has_table("customers"):
            return
        if conn.dialect.name == "sqlite":
            conn.exec_driver_sql("BEGIN IMMEDIATE")
        existing = {col["name"] for col in inspect(conn).get_columns("customers")}
        for name in ("customer_number", "salutation", "birth_date", "mobile", "street",
                     "house_number", "postal_code", "city", "updated_at", "demo_key"):
            if name not in existing:
                column = Customer.__table__.c[name]
                definition = CreateColumn(column).compile(dialect=conn.dialect)
                conn.exec_driver_sql(f"ALTER TABLE customers ADD COLUMN {definition}")
        conn.exec_driver_sql("UPDATE customers SET updated_at = created_at WHERE updated_at IS NULL")
        for index in Customer.__table__.indexes:
            if index.unique:
                index.create(conn, checkfirst=True)


def validate(data, creating):
    if not data or data.keys() - (TEXT_FIELDS.keys() | {"birth_date", "advisor_id", "is_archived"}):
        raise ValueError("Unbekannte oder fehlende Eingabefelder.")
    if creating and ("is_archived" in data or not {"first_name", "last_name"} <= data.keys()):
        raise ValueError("Für neue Kunden sind Vor- und Nachname erforderlich. Neue Akten sind aktiv.")
    if "is_archived" in data and type(data["is_archived"]) is not bool:
        raise ValueError("Ungültiger Archivstatus.")
    result = {}
    for key, limit in TEXT_FIELDS.items():
        if key not in data:
            continue
        value = data[key]
        if value is not None and (not isinstance(value, str) or not value.isprintable() or len(value) > limit):
            raise ValueError("Ein Textfeld enthält ungültige Zeichen oder ist zu lang.")
        value = (value or "").strip() or None
        if key in ("first_name", "last_name") and not value:
            raise ValueError("Bitte Vor- und Nachnamen angeben.")
        if value:
            if key == "email":
                value = normalize_email(value)
                if not value:
                    raise ValueError("Bitte eine gültige E-Mail-Adresse eingeben.")
            if key == "salutation" and value not in ("Herr", "Frau", "Divers"):
                raise ValueError("Ungültige Anrede.")
            if key == "postal_code" and not re.fullmatch(r"[0-9]{5}", value):
                raise ValueError("Bitte eine fünfstellige Postleitzahl eingeben.")
            if key in ("phone", "mobile") and (
                not re.fullmatch(r"\+?[0-9() /.-]+", value) or not 3 <= sum(c.isdigit() for c in value) <= 20
            ):
                raise ValueError("Bitte Telefon- und Mobilfunknummer prüfen.")
        result[key] = value
    if "birth_date" in data:
        raw = data["birth_date"]
        if raw in (None, ""):
            result["birth_date"] = None
        else:
            try:
                birthday = date.fromisoformat(raw)
                if birthday.isoformat() != raw or birthday > date.today():
                    raise ValueError
            except (TypeError, ValueError):
                raise ValueError("Bitte ein gültiges Geburtsdatum bis heute eingeben.") from None
            result["birth_date"] = birthday
    return result


def serialize(customer, detail=False):
    data = {field: getattr(customer, field) for field in (
        "id", "customer_number", "first_name", "last_name", "advisor_id", "is_archived",
    )}
    data["advisor_name"] = customer.advisor.full_name
    if detail:
        data.update({field: getattr(customer, field) for field in TEXT_FIELDS})
        data["birth_date"] = customer.birth_date.isoformat() if customer.birth_date else None
        for field in ("created_at", "updated_at"):
            data[field] = getattr(customer, field).replace(tzinfo=timezone.utc).isoformat()
    return data


def register_customers(app, db, User, Customer, AdvisorChange, required):
    api = Blueprint("customers", __name__, url_prefix="/api/customers")

    def visible():
        query = db.select(Customer)
        if g.user.role != "admin":
            query = query.where(Customer.advisor_id == g.user.id)
        return query

    def find(customer_id):
        if customer_id >= 2**63:
            return None
        return db.session.scalar(visible().where(Customer.id == customer_id))

    @api.get("/count")
    @required
    def count():
        active = visible().filter_by(is_archived=False).subquery()
        return jsonify(active=db.session.scalar(db.select(db.func.count()).select_from(active)))

    @api.get("")
    @required
    def customers():
        args = request.args
        if set(args) - {"status", "q", "advisor_id"} or any(len(args.getlist(k)) != 1 for k in args):
            return error("Ungültige Suchparameter.")
        status = args.get("status", "active")
        term = args.get("q", "").strip()
        if status not in ("active", "archived", "all") or len(term) > 200 or not term.isprintable():
            return error("Ungültiger Filter oder Suchbegriff.")
        query = visible()
        if status != "all":
            query = query.where(Customer.is_archived == (status == "archived"))
        if "advisor_id" in args:
            if g.user.role != "admin":
                return error("Beraterfilter nur für Administratoren.", 403)
            if not re.fullmatch(r"[1-9][0-9]{0,17}", args["advisor_id"]):
                return error("Ungültiger Beraterfilter.")
            query = query.where(Customer.advisor_id == int(args["advisor_id"]))
        for word in term.casefold().split():
            query = query.where(db.or_(*(
                db.func.casefold(col).contains(word, autoescape=True)
                for col in (Customer.first_name, Customer.last_name, Customer.customer_number)
            )))
        query = query.options(db.joinedload(Customer.advisor)).order_by(
            Customer.last_name, Customer.first_name, Customer.id
        )
        return jsonify(customers=[serialize(c) for c in db.session.scalars(query)])

    @api.get("/<int:customer_id>")
    @required
    def customer(customer_id):
        row = find(customer_id)
        if row is None:
            return error("Kundenakte nicht gefunden.", 404)
        return jsonify(customer=serialize(row, True))

    @api.post("")
    @api.patch("/<int:customer_id>")
    @required
    def save(customer_id=None):
        creating = customer_id is None
        row = Customer() if creating else find(customer_id)
        if row is None:
            return error("Kundenakte nicht gefunden.", 404)
        data = g.data
        if g.user.role != "admin" and "advisor_id" in data:
            return error("Nur die Administration darf Kunden zuordnen.", 403)
        try:
            values = validate(data, creating)
        except ValueError as exc:
            return error(str(exc))
        if creating or "advisor_id" in data:
            advisor_id = data.get("advisor_id") if g.user.role == "admin" else g.user.id
            if type(advisor_id) is not int or not 0 < advisor_id < 2**63:
                return error("Bitte einen aktiven Berater auswählen.")
            advisor = db.session.get(User, advisor_id)
            if not advisor or not advisor.is_active or advisor.role != "berater":
                return error("Bitte einen aktiven Berater auswählen.")
            if not creating and row.advisor_id != advisor_id:
                db.session.add(AdvisorChange(customer_id=row.id, previous_id=row.advisor_id,
                                             next_id=advisor_id, changed_by=g.user.id))
            row.advisor = advisor
        for key, value in values.items():
            setattr(row, key, value)
        if "is_archived" in data:
            row.is_archived = data["is_archived"]
        row.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
        db.session.add(row)
        db.session.flush()
        result = serialize(row, True)
        db.session.commit()
        return jsonify(customer=result), 201 if creating else 200

    app.register_blueprint(api)

    @app.cli.command("demo-customers")
    def demo_customers():
        """Legt je zwei fiktive Akten für Artur und Marius an."""
        added = 0
        for alias, names in (("artur", ("Lina", "Paul")), ("marius", ("Mira", "Jonas"))):
            advisor = db.session.scalar(db.select(User).filter_by(
                email=f"{alias}@example.com", role="berater", is_active=True
            ))
            if not advisor:
                raise click.ClickException(f"Aktives Demo-Beraterkonto {alias}@example.com fehlt.")
            for name in names:
                key = f"{alias}-{name.lower()}"
                if not db.session.scalar(db.select(Customer.id).filter_by(demo_key=key)):
                    db.session.add(Customer(first_name=name, last_name="Beispiel", advisor=advisor,
                                            demo_key=key, email=f"{key}@example.com"))
                    added += 1
        db.session.commit()
        click.echo(f"{added} fiktive Kunden angelegt.")
