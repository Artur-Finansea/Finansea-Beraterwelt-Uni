"""Sitzungen, Zugriffsregeln und Benutzerverwaltung."""
import hashlib
import re
import secrets
import time
from functools import wraps

import click
from flask import Blueprint, g, jsonify, request, session
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def profile(user):
    return {field: getattr(user, field) for field in ("id", "email", "full_name", "role", "is_active")}


def valid_password(value):
    return isinstance(value, str) and 15 <= len(value) <= 128 and bool(value.strip())


def normalize_email(value):
    if not isinstance(value, str):
        return ""
    value = value.strip().lower()
    local, _, domain = value.partition("@")
    if len(value) > 255 or len(local) > 64 or not re.fullmatch(
        r"[a-z0-9_+%-]+(?:\.[a-z0-9_+%-]+)*", local
    ):
        return ""
    if "." not in domain or not all(
        re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", part)
        for part in domain.split(".")
    ):
        return ""
    return value


def error(message, status=400):
    return jsonify(error=message), status


def register_auth(app, db, User, LoginSession, LoginFailure):
    api = Blueprint("accounts", __name__, url_prefix="/api")
    dummy_hash = generate_password_hash(secrets.token_urlsafe())
    password_hint = "Bitte ein Passwort mit 15 bis 128 Zeichen wählen."

    def find_user(email):
        return db.session.scalar(db.select(User).where(db.func.lower(User.email) == email))

    def revoke(user):
        db.session.execute(db.delete(LoginSession).where(LoginSession.user_id == user.id))

    @app.after_request
    def private_response(response):
        if request.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.before_request
    def protect_writes():
        if request.url_rule is None:
            return
        if request.method in ("GET", "HEAD", "OPTIONS") or not request.path.startswith("/api/"):
            return
        token = request.headers.get("X-CSRF-Token", "")
        if not token or not token.isascii() or not secrets.compare_digest(token, session.get("csrf", "")):
            return error("Sicherheitsprüfung fehlgeschlagen. Bitte Seite neu laden.", 403)
        if request.blueprint in {"meetings", "history", "scenarios"}:
            request.max_content_length = 65536
        if request.blueprint in {"insurance", "documents"}:
            request.max_content_length = 1024 * 1024
        g.data = request.get_json(silent=True)
        if not isinstance(g.data, dict):
            return error("JSON-Objekt erwartet.")
        # SQLite-Schreibvorgänge vor Rollenprüfung und Admin-Zählung serialisieren.
        if db.engine.dialect.name == "sqlite":
            db.session.execute(db.text("BEGIN IMMEDIATE"))

    def required(view=None, *, admin=False):
        def decorate(fn):
            @wraps(fn)
            def checked(*args, **kwargs):
                key = digest(session.get("sid", ""))
                record = db.session.get(LoginSession, key)
                if not record or record.expires <= time.time():
                    return error("Bitte erneut anmelden.", 401)
                g.user = db.session.get(User, record.user_id)
                if not g.user or not g.user.is_active:
                    return error("Bitte erneut anmelden.", 401)
                if admin and g.user.role != "admin":
                    return error("Keine Berechtigung.", 403)
                return fn(*args, **kwargs)
            return checked
        return decorate(view) if view else decorate

    @api.get("/auth/csrf")
    def csrf():
        return jsonify(csrf=session.setdefault("csrf", secrets.token_urlsafe(32)))

    @api.post("/auth/login")
    def login():
        data = g.data
        email = normalize_email(data.get("email"))
        password = data.get("password")
        if set(data) != {"email", "password"} or not email or not isinstance(password, str) or not 1 <= len(password) <= 128:
            return error("E-Mail oder Passwort ungültig.", 401)

        now = int(time.time())
        # Nur im abgeschotteten Compose-Netz überschreibt Nginx diesen Header.
        source = request.remote_addr
        if app.config["TRUST_NGINX"]:
            source = request.headers.get("X-Real-IP") or source
        account, address = digest(email), digest(source or "")
        db.session.execute(db.delete(LoginFailure).where(LoginFailure.timestamp <= now - 900))
        for condition, limit in ((LoginFailure.account == account, 5), (LoginFailure.address == address, 30)):
            if db.session.scalar(db.select(db.func.count()).select_from(LoginFailure).where(condition)) >= limit:
                return error("Zu viele Anmeldeversuche. Bitte später erneut versuchen.", 429)

        user = find_user(email)
        matches = check_password_hash(user.password_hash if user else dummy_hash, password)
        if not matches or not user or not user.is_active:
            db.session.add(LoginFailure(account=account, address=address, timestamp=now))
            db.session.commit()
            return error("E-Mail oder Passwort ungültig.", 401)

        db.session.execute(db.delete(LoginFailure).where(LoginFailure.account == account))
        return start_session(user)

    def start_session(user):
        now = int(time.time())
        db.session.execute(db.delete(LoginSession).where(
            (LoginSession.expires <= now) | (LoginSession.digest == digest(session.get("sid", "")))
        ))
        sid = secrets.token_urlsafe(32)
        db.session.add(LoginSession(
            digest=digest(sid), user_id=user.id,
            expires=now + int(app.permanent_session_lifetime.total_seconds()),
        ))
        result = profile(user)
        db.session.commit()
        session.clear()
        session.permanent = True
        session.update(sid=sid, csrf=secrets.token_urlsafe(32))
        return jsonify(user=result, csrf=session["csrf"])

    @api.get("/auth/me")
    @required
    def me():
        return jsonify(user=profile(g.user))

    @api.post("/auth/logout")
    @required
    def logout():
        if g.data:
            return error("Keine zusätzlichen Felder erlaubt.")
        db.session.delete(db.session.get(LoginSession, digest(session["sid"])))
        db.session.commit()
        session.clear()
        return "", 204

    @api.post("/auth/change-password")
    @required
    def change_password():
        current = g.data.get("current_password")
        new = g.data.get("new_password")
        if set(g.data) != {"current_password", "new_password"} or not valid_password(new):
            return error(password_hint)
        if not isinstance(current, str) or len(current) > 128 or not check_password_hash(g.user.password_hash, current):
            return error("Das bisherige Passwort stimmt nicht.")
        if current == new:
            return error("Bitte ein anderes Passwort wählen.")
        g.user.password_hash = generate_password_hash(new)
        revoke(g.user)
        db.session.commit()
        session.clear()
        return "", 204

    @api.get("/users")
    @required(admin=True)
    def users():
        return jsonify(users=[profile(u) for u in db.session.scalars(db.select(User).order_by(User.full_name))])

    @api.post("/users")
    @api.patch("/users/<int:user_id>")
    @required(admin=True)
    def save_user(user_id=None):
        data = g.data
        creating = user_id is None
        allowed = {"full_name", "email", "role", "is_active"}
        if creating:
            allowed.add("password")
        if not data or set(data) - allowed:
            return error("Ungültige Eingabefelder.")
        user = User(role="berater", is_active=True) if creating else db.session.get(User, user_id)
        if user is None:
            return error("Benutzer nicht gefunden.", 404)
        name = data.get("full_name", user.full_name)
        email = normalize_email(data.get("email", user.email))
        role = data.get("role", user.role)
        active = data.get("is_active", user.is_active)
        if not isinstance(name, str) or not name.isprintable() or not name.strip() or len(name) > 150:
            return error("Bitte einen Namen mit höchstens 150 Zeichen angeben.")
        if not email or role not in ("admin", "berater") or type(active) is not bool:
            return error("E-Mail, Rolle oder Kontostatus ungültig.")
        existing = find_user(email)
        if existing and existing.id != user_id:
            return error("Diese E-Mail ist bereits vergeben.", 409)
        if creating:
            if not valid_password(data.get("password")):
                return error(password_hint)
            user.password_hash = generate_password_hash(data["password"])
            db.session.add(user)
        else:
            if user.is_active and user.role == "admin" and (not active or role != "admin"):
                other = db.select(User.id).filter_by(role="admin", is_active=True).where(User.id != user.id)
                if db.session.scalar(other) is None:
                    return error("Mindestens ein aktiver Administrator muss bleiben.", 409)
            if (user.role, user.email, user.is_active) != (role, email, active):
                revoke(user)
        user.full_name, user.email, user.role, user.is_active = name.strip(), email, role, active
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return error("Benutzer konnte nicht gespeichert werden.", 409)
        return jsonify(user=profile(user)), 201 if creating else 200

    @api.post("/users/<int:user_id>/reset-password")
    @required(admin=True)
    def reset_password(user_id):
        user = db.session.get(User, user_id)
        if not user:
            return error("Benutzer nicht gefunden.", 404)
        if user.id == g.user.id:
            return error("Bitte die eigene Passwortänderung verwenden.")
        if set(g.data) != {"new_password"} or not valid_password(g.data["new_password"]):
            return error(password_hint)
        user.password_hash = generate_password_hash(g.data["new_password"])
        revoke(user)
        db.session.commit()
        return "", 204

    app.register_blueprint(api)

    @app.cli.command("demo-users")
    def demo_users():
        """Fiktive Konten einmalig anlegen. Passwörter verdeckt abfragen."""
        for alias, name in (("admin", "Demo Administration"), ("artur", "Artur"), ("marius", "Marius")):
            email = f"{alias}@example.com"
            if find_user(email):
                click.echo(f"{email} bereits vorhanden, unverändert.")
                continue
            password = click.prompt(f"Passwort für {email} (15–128 Zeichen)", hide_input=True, confirmation_prompt=True)
            if not valid_password(password):
                raise click.ClickException(password_hint)
            db.session.add(User(full_name=name, email=email, role="admin" if alias == "admin" else "berater",
                                password_hash=generate_password_hash(password)))
            db.session.commit()
            click.echo(f"{email} angelegt.")

    return required, start_session
