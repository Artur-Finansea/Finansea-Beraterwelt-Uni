"""Nur als schreibgeschützte Datei im isolierten lokalen Demo-Projekt verfügbar."""
import secrets

from flask import g, jsonify, request
from werkzeug.security import generate_password_hash


ACCOUNTS = {
    "admin": ("Administrator", "admin"),
    "artur": ("Artur", "berater"),
    "marius": ("Marius", "berater"),
}


def register_demo(app, db, User, start_session):
    def bound_account(alias):
        return db.session.scalar(
            db.text("SELECT user_id FROM demo_accounts WHERE alias = :alias"), {"alias": alias}
        )

    def prepare_demo():
        # Die feste Bindung verhindert eine Übernahme durch spätere E-Mail-Änderungen.
        db.session.execute(db.text("""
            CREATE TABLE IF NOT EXISTS demo_accounts (
                alias TEXT PRIMARY KEY, user_id INTEGER NOT NULL UNIQUE REFERENCES users(id)
            )
        """))
        for alias, (label, role) in ACCOUNTS.items():
            if bound_account(alias) is not None:
                continue
            email = f"{alias}@example.com"
            user = db.session.scalar(db.select(User).where(db.func.lower(User.email) == email))
            if user is None:
                user = User(email=email, full_name=label, role=role,
                            password_hash=generate_password_hash(secrets.token_urlsafe(32)))
                db.session.add(user)
                db.session.flush()
            if user.role == role:
                db.session.execute(
                    db.text("INSERT INTO demo_accounts (alias, user_id) VALUES (:alias, :uid)"),
                    {"alias": alias, "uid": user.id},
                )
        db.session.commit()

    @app.get("/api/auth/demo")
    def demo_options():
        return jsonify(accounts=[{"alias": key, "label": label}
                                 for key, (label, _) in ACCOUNTS.items()])

    @app.post("/api/auth/demo-login")
    def demo_login():
        if request.origin and request.origin != request.host_url.rstrip("/"):
            return jsonify(error="Ungültiger Ursprung."), 403
        alias = g.data.get("alias")
        if set(g.data) != {"alias"} or not isinstance(alias, str) or alias not in ACCOUNTS:
            return jsonify(error="Ungültige Demo-Auswahl."), 400
        uid = bound_account(alias)
        user = db.session.get(User, uid) if uid else None
        if (not user or not user.is_active or user.email.lower() != f"{alias}@example.com"
                or user.role != ACCOUNTS[alias][1]):
            return jsonify(error="Dieses Demo-Konto ist nicht verfügbar."), 403
        return start_session(user)

    return prepare_demo
