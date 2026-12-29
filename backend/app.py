import os
import secrets
from datetime import timedelta
import sqlite3
from pathlib import Path

import click
from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event
from sqlalchemy.engine import Engine

if __package__:
    from .auth import register_auth
    from .customers import migrate_customers, register_customers
    from .meetings import register_meetings
    from .history import register_history
    from . import insurance, documents
    from .scenarios import register_scenarios
else:
    from auth import register_auth
    from customers import migrate_customers, register_customers
    from meetings import register_meetings
    from history import register_history
    import insurance, documents
    from scenarios import register_scenarios


db = SQLAlchemy()
insurance_tables = insurance.models(db)
Document = documents.model(db)


@event.listens_for(Engine, "connect")
def enable_sqlite_foreign_keys(dbapi_connection, _connection_record):
    """Aktiviert die Fremdschlüsselprüfung für jede SQLite-Verbindung."""
    if isinstance(dbapi_connection, sqlite3.Connection):
        dbapi_connection.create_function("casefold", 1, str.casefold)
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


class User(db.Model):
    __tablename__ = "users"
    __table_args__ = (
        db.CheckConstraint(
            "role IN ('admin', 'berater')",
            name="ck_users_role",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(255), nullable=False, unique=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="berater")
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        server_default=db.func.now(),
    )

    customers = db.relationship(
        "Customer",
        foreign_keys="Customer.advisor_id",
        back_populates="advisor",
    )
    consultations = db.relationship(
        "Consultation",
        foreign_keys="Consultation.advisor_id",
        back_populates="advisor",
    )
    assigned_tasks = db.relationship(
        "Task",
        foreign_keys="Task.assigned_to",
        back_populates="assignee",
    )
    created_tasks = db.relationship(
        "Task",
        foreign_keys="Task.created_by",
        back_populates="creator",
    )


class Customer(db.Model):
    __tablename__ = "customers"

    id = db.Column(db.Integer, primary_key=True)
    customer_number = db.Column(db.String(24), db.Computed("printf('K-%06d', id)", persisted=False))
    salutation = db.Column(db.String(20))
    birth_date = db.Column(db.Date)
    mobile = db.Column(db.String(50))
    street = db.Column(db.String(150))
    house_number = db.Column(db.String(20))
    postal_code = db.Column(db.String(5))
    city = db.Column(db.String(100))
    updated_at = db.Column(db.DateTime, default=db.func.now(), onupdate=db.func.now())
    demo_key = db.Column(db.String(32))
    __table_args__ = (
        db.Index("ux_customer_number", "customer_number", unique=True),
        db.Index("ux_customer_demo", "demo_key", unique=True),
    )
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(255))
    phone = db.Column(db.String(50))
    advisor_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    is_archived = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        server_default=db.func.now(),
    )

    advisor = db.relationship(
        "User",
        foreign_keys=[advisor_id],
        back_populates="customers",
    )
    consultations = db.relationship(
        "Consultation",
        back_populates="customer",
    )
    tasks = db.relationship(
        "Task",
        back_populates="customer",
        passive_deletes=True,
    )


class AdvisorChange(db.Model):
    __tablename__ = "advisor_changes"
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.ForeignKey("customers.id"), nullable=False, index=True)
    previous_id = db.Column(db.ForeignKey("users.id"), nullable=False)
    next_id = db.Column(db.ForeignKey("users.id"), nullable=False)
    changed_by = db.Column(db.ForeignKey("users.id"), nullable=False)
    changed_at = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)


class Consultation(db.Model):
    __tablename__ = "consultations"
    __table_args__ = (
        db.CheckConstraint(
            "consultation_type IN ('Erstgespräch', 'Beratung')",
            name="ck_consultations_type",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(
        db.Integer,
        db.ForeignKey("customers.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    advisor_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    consultation_type = db.Column(db.String(30), nullable=False)
    meeting_at = db.Column(db.DateTime(timezone=True), nullable=False)
    subject = db.Column(db.String(255), nullable=False)
    notes = db.Column(db.Text)
    status = db.Column(db.String(50), nullable=False, default="geplant")
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        server_default=db.func.now(),
    )

    customer = db.relationship(
        "Customer",
        foreign_keys=[customer_id],
        back_populates="consultations",
    )
    advisor = db.relationship(
        "User",
        foreign_keys=[advisor_id],
        back_populates="consultations",
    )


class FirstMeeting(db.Model):
    """Optionale 1:1-Erweiterung. Bestehende Beratungen bleiben unverändert."""
    __tablename__ = "first_meetings"
    consultation_id = db.Column(db.ForeignKey("consultations.id"), primary_key=True)
    answers = db.Column(db.JSON, nullable=False)
    results = db.Column(db.JSON, nullable=False)
    revision = db.Column(db.Integer, nullable=False, default=1)
    updated_at = db.Column(db.DateTime, nullable=False, default=db.func.now())
    consultation = db.relationship(Consultation)
    __mapper_args__ = {"version_id_col": revision}


class Advice(db.Model):
    """Fachliche Unterart einer Beratung, ohne Änderung der alten Typprüfung."""
    __tablename__ = "advice"
    consultation_id = db.Column(db.ForeignKey("consultations.id"), primary_key=True)
    kind = db.Column(db.String(50), nullable=False)
    fields = db.Column(db.JSON, nullable=False)
    source_id = db.Column(db.ForeignKey("first_meetings.consultation_id"))
    revision = db.Column(db.Integer, nullable=False, default=1)
    updated_at = db.Column(db.DateTime, nullable=False, default=db.func.now())
    __mapper_args__ = {"version_id_col": revision}


class Addendum(db.Model):
    __tablename__ = "consultation_addenda"
    id = db.Column(db.Integer, primary_key=True)
    consultation_id = db.Column(db.ForeignKey("consultations.id"), nullable=False, index=True)
    author_id = db.Column(db.ForeignKey("users.id"), nullable=False)
    author = db.relationship(User)
    body = db.Column(db.Text, nullable=False)
    shared = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=db.func.now())


class Task(db.Model):
    __tablename__ = "tasks"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    due_date = db.Column(db.Date)
    status = db.Column(db.String(50), nullable=False, default="offen")
    priority = db.Column(db.String(20), nullable=False, default="mittel")
    assigned_to = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    created_by = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    customer_id = db.Column(
        db.Integer,
        db.ForeignKey("customers.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        server_default=db.func.now(),
    )

    assignee = db.relationship(
        "User",
        foreign_keys=[assigned_to],
        back_populates="assigned_tasks",
    )
    creator = db.relationship(
        "User",
        foreign_keys=[created_by],
        back_populates="created_tasks",
    )
    customer = db.relationship(
        "Customer",
        foreign_keys=[customer_id],
        back_populates="tasks",
    )


class ScenarioRevision(db.Model):
    __tablename__ = "scenario_revisions"
    __table_args__ = (db.UniqueConstraint("group_id", "version"),)
    id = db.Column(db.Integer, primary_key=True)
    group_id = db.Column(db.String(32), nullable=False)
    version = db.Column(db.Integer, nullable=False)
    customer_id = db.Column(db.ForeignKey("customers.id"), nullable=False, index=True)
    author_id = db.Column(db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())
    payload = db.Column(db.JSON, nullable=False)


class ProductTemplate(db.Model):
    __tablename__ = "product_templates"
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.ForeignKey("users.id"), nullable=False, index=True)
    fields = db.Column(db.JSON, nullable=False)


class LoginSession(db.Model):
    __tablename__ = "login_sessions"
    digest = db.Column(db.String(64), primary_key=True)
    user_id = db.Column(db.ForeignKey("users.id"), nullable=False, index=True)
    expires = db.Column(db.BigInteger, nullable=False, index=True)


class LoginFailure(db.Model):
    __tablename__ = "login_failures"
    id = db.Column(db.Integer, primary_key=True)
    account = db.Column(db.String(64), nullable=False, index=True)
    address = db.Column(db.String(64), nullable=False, index=True)
    timestamp = db.Column(db.BigInteger, nullable=False, index=True)


def demo_enabled():
    mode = os.getenv("DEMO_MODE", "false").strip().lower()
    if mode in {"", "false", "0", "off", "no"}:
        return False
    if (mode != "true" or os.getenv("APP_ENV") != "local-demo"
            or os.getenv("DATABASE_URL") != "sqlite:////app/instance/demo.db"
            or os.getenv("FLASK_ENV", "").lower() in {"prod", "production"}
            or any(key.startswith(("WEBSITE_", "AZURE_", "CONTAINER_APP_", "KUBERNETES_"))
                   and value for key, value in os.environ.items())):
        raise RuntimeError("DEMO_MODE erfordert die isolierte lokale Demo-Umgebung.")
    return True


def create_app(test_config=None):
    backend_directory = Path(__file__).resolve().parent
    instance_directory = backend_directory / "instance"
    app = Flask(
        __name__,
        instance_path=str(instance_directory),
        instance_relative_config=True,
    )
    database_path = instance_directory / "finansea.db"

    app.config.from_mapping(
        DEMO_MODE=demo_enabled(),
        SECRET_KEY=os.getenv("SECRET_KEY") or secrets.token_hex(32),
        SESSION_COOKIE_NAME="finansea_session",
        TRUST_NGINX=os.getenv("TRUST_NGINX") == "true",
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE", "false").lower() in {"1", "true", "yes"},
        PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
        SESSION_REFRESH_EACH_REQUEST=False,
        MAX_CONTENT_LENGTH=16384,
        SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL") or f"sqlite:///{database_path.as_posix()}",
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )

    if test_config:
        app.config.update(test_config)

    if app.config["DEMO_MODE"]:
        # Nur das separate Demo-Buildziel enthält dieses Modul.
        if __package__:
            from .local_demo import register_demo
        else:
            from local_demo import register_demo
        app.config.update(
            SESSION_COOKIE_NAME="finansea_local_demo",
            TRUSTED_HOSTS=["localhost", "127.0.0.1"],
            SECRET_KEY=secrets.token_hex(32),
        )

    db.init_app(app)
    required, start_session = register_auth(app, db, User, LoginSession, LoginFailure)
    if app.config["DEMO_MODE"]:
        prepare_demo = register_demo(app, db, User, start_session)
    register_customers(app, db, User, Customer, AdvisorChange, required)
    register_scenarios(app, db, Customer, ScenarioRevision, ProductTemplate, required)
    register_meetings(app, db, Customer, Consultation, FirstMeeting, required)
    register_history(app, db, Customer, Consultation, FirstMeeting, Advice, Addendum, required)
    insurance.register_insurance(app, db, Customer, required, insurance_tables)
    documents.register(app, db, required, Document, Customer, Consultation, FirstMeeting, Advice,
                       insurance_tables[0], ScenarioRevision)

    @app.route("/")
    def home():
        return "Willkommen bei der Finansea-Beraterwelt!"

    @app.route("/api/status")
    def status():
        return jsonify({
            "projekt": "Finansea-Beraterwelt",
            "status": "Backend läuft erfolgreich",
            "version": "1.0",
        })

    @app.cli.command("init-db")
    def init_db_command():
        """Legt fehlende Datenbanktabellen an, ohne vorhandene Daten zu löschen."""
        url = db.engine.url
        if url.get_backend_name() == "sqlite" and url.database not in (None, "", ":memory:"):
            Path(url.database).parent.mkdir(parents=True, exist_ok=True)

        migrate_customers(db, Customer)
        db.create_all()
        if app.config["DEMO_MODE"]:
            prepare_demo()
        click.echo("Datenbanktabellen wurden angelegt oder waren bereits vorhanden.")

    return app


app = create_app()


if __name__ == "__main__":
    debug_mode = os.getenv("FLASK_DEBUG", "").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }
    app.run(debug=debug_mode)
