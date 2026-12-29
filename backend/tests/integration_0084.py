"""Optionaler Vergleich der vier Git-Stände mit dem lokalen Integrationsstand.

Vom Projektstamm mit der Testumgebung starten. Benötigt die vier Git-Objekte.
Die temporären Verzeichnisse enthalten ausschließlich eigene fiktive Testdaten.
"""
import io
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
SOURCES = {
    "combined": ("b33d8c6d8c258b7c4a2a97d8d8bd56f84f63d6be", 17),
    "main": ("02d28be3b97e5cb9442dff96eee167298260feaf", 10),
    "insurance": ("e679c50d545593d4185569d67f9672897cb00799", 15),
    "retirement": ("82b35e89950963133197eef544c90bd6cd45568d", 12),
}


def run_backend(kind, database):
    sys.path[:0] = ["backend", "backend/tests"]
    from app import create_app, db
    app = create_app(dict(TESTING=True, SQLALCHEMY_DATABASE_URI="sqlite:///" + database,
                          SESSION_COOKIE_SECURE=False))
    runner = app.test_cli_runner()
    for _ in range(2 if kind == "integration" else 1):
        result = runner.invoke(args=["init-db"])
        assert result.exit_code == 0, result.exception
        if kind == "integration":
            current = snapshot(database)
            if _:
                assert current == previous
            previous = current
    if kind != "integration":
        from secrets import token_urlsafe
        from test_auth import login, write
        from test_customers import create
        from test_meetings import start
        from test_history import new
        app.password = token_urlsafe()
        assert runner.invoke(args=["demo-users"], input=(app.password + "\n") * 6).exit_code == 0
        client = app.test_client()
        assert login(client, "artur").status_code == 200
        assert create(client).status_code == 201
        start(client)
        assert new(client).status_code == 201
        if kind in ("insurance", "combined"):
            from test_insurance import DATA, PLAN, ROOT as contracts
            assert write(client, contracts, DATA).json["id"] == 1
            plans = contracts + "/plans"
            assert write(client, plans, PLAN).json["id"] == 1
            assert write(client, plans + "/1", dict(PLAN, revision=1, closed=True,
                                                    shared=True), "PATCH").json["revision"] == 2
        if kind in ("retirement", "combined"):
            from test_scenarios import BASE, pair, plan
            assert write(client, BASE + "/templates", dict(product=plan())).json["items"]
            row = write(client, BASE, pair()).json
            assert write(client, BASE + "/" + row["id"], dict(pair(), revision=1,
                                                             closed=True), "PUT").status_code == 201
    routes = [method + " " + rule.rule for rule in app.url_map.iter_rules()
              if rule.rule.startswith("/api/") for method in rule.methods - {"HEAD", "OPTIONS"}]
    assert len(set(routes)) == len(routes)
    assert set(db.metadata.tables) == set(snapshot(database))
    print(json.dumps(sorted(routes)))


def snapshot(database):
    from contextlib import closing
    with closing(sqlite3.connect(database)) as conn:
        assert not conn.execute("PRAGMA foreign_key_check").fetchall()
        assert conn.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        return {name: (conn.execute(f'PRAGMA foreign_key_list("{name}")').fetchall(),
                       conn.execute(f'SELECT * FROM "{name}" ORDER BY rowid').fetchall())
                for name, in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}


def check():
    expected = set()
    for kind in ["empty", *SOURCES]:
        with tempfile.TemporaryDirectory(dir=ROOT / "instance") as folder:
            database = (Path(folder) / "check.db").as_posix()

            def run(mode, cwd):
                env = dict(os.environ, DATABASE_URL="sqlite:///" + database, DEMO_MODE="false")
                args = [sys.executable, "-B", str(Path(__file__).resolve()), mode, database]
                return set(json.loads(subprocess.check_output(args, cwd=cwd, env=env)))

            if kind != "empty":
                ref, count = SOURCES[kind]
                archive = subprocess.check_output(["git", "archive", "--format=zip", ref, "backend"], cwd=ROOT)
                with zipfile.ZipFile(io.BytesIO(archive)) as files:
                    for name in files.namelist():
                        if name.endswith(".py"):
                            files.extract(name, folder)
                expected |= run(kind, folder)
            before = snapshot(database)
            assert len(before) == (0 if kind == "empty" else count)
            if kind != "empty":
                assert len(before["consultations"][1]) == 2
            if kind in ("insurance", "retirement"):
                history = "insurance_versions" if kind == "insurance" else "scenario_revisions"
                assert len(before[history][1]) == 2
            routes = run("integration", ROOT)
            after = snapshot(database)
            assert len(after) == 18 and all(after[k] == v for k, v in before.items())
            if kind == "empty":
                baseline = {k: v[0] for k, v in after.items()}
            assert baseline == {k: v[0] for k, v in after.items()}
            print(kind, len(before), "-> 18, preserved rows", sum(len(v[1]) for v in before.values()))
    expected |= {"POST /api/customers/<int:cid>/scenarios/" + path for path in ("report", "pdf")}
    prefix = "/api/customers/<int:cid>/documents"
    expected |= {method + " " + prefix + suffix for method, suffix in [
        ("GET", ""), ("POST", ""), ("GET", "/sources"), ("GET", "/<int:did>"),
        ("PUT", "/<int:did>"), ("POST", "/<int:did>/correct"), ("POST", "/<int:did>/preview"),
        ("POST", "/<int:did>/finalize"), ("GET", "/<int:did>/pdf")]}
    assert expected == routes, expected ^ routes
    print(len(routes), "API method/path pairs,", sum(map(len, baseline.values())), "foreign keys")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        (ROOT / "instance").mkdir(exist_ok=True)
        check()
    else:
        run_backend(*sys.argv[1:])
