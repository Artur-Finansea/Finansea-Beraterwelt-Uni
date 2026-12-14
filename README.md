# Finansea-Beraterwelt-Uni

Die Finansea-Beraterwelt ist ein kleines Dashboard mit einem React-/Bootstrap-Frontend und einem Python-Flask-Backend. Das Frontend ruft den Backend-Status über `/api/status` ab. Die lokalen Anwendungsdaten werden mit SQLite und Flask-SQLAlchemy verwaltet.

## Schnellstart für die Seminarabgabe

1. Docker Desktop mit Linux-Containern installieren und starten. Unter Windows WSL 2 aktivieren. Alternativ Docker Engine mit aktuellem Compose verwenden. `docker version` muss Client und Server anzeigen.
2. Den vollständigen Projektordner mit `docker-compose.yml` öffnen. Port 8080 muss frei sein. Beim ersten Build ist Internetzugang für Images und Pakete erforderlich. Python, Node.js und eine lokale Datenbankinstallation sind für diesen Weg entbehrlich.
3. Im Terminal in diesem Ordner **einen** der folgenden Befehle ausführen.

Für die vom Professor vorgegebene Schreibweise zuerst mit `docker-compose version` die Verfügbarkeit prüfen.

```powershell
docker-compose up --build
```

Alternativ mit dem Compose-Plugin (`docker compose version`).

```powershell
docker compose up --build
```

Das Terminal geöffnet lassen. In einem zweiten Terminal zeigt `docker compose ps` nach dem Start für beide Dienste `healthy`. Unter [localhost:8080](http://localhost:8080) erscheint das Dashboard mit „Backend läuft erfolgreich“. [Die Status-API](http://localhost:8080/api/status) liefert JSON. Die drei Kennzahlen sind Platzhalter. Eine Anmeldung ist noch nicht erforderlich.

### Stoppen und erneut starten

| Aktion | Befehl |
| --- | --- |
| Im Vordergrund beenden | Strg+C |
| Im Hintergrund starten und auf Healthchecks warten | `docker compose up --build -d --wait` |
| Laufende Container anhalten | `docker compose stop` |
| Angehaltene Container wieder starten | `docker compose start` |
| Container und Projektnetzwerke entfernen, Daten behalten | `docker compose down` |
| Nach `down` oder Codeänderungen wieder starten | `docker compose up --build` |
| Fehler untersuchen | `docker compose logs --tail 80 backend frontend` |

Die Befehle funktionieren auch mit dem Präfix `docker-compose`, wenn es installiert ist. **Kein `down -v` verwenden**, da dadurch das Datenvolume gelöscht würde. Bei einem scheinbar leeren Datenbestand zuerst den Compose-Projektnamen prüfen. Ein anderer Ordnername kann ein anderes Volume ergeben.

### Architektur und Daten

Nur Nginx ist über `127.0.0.1:8080` erreichbar. Der Build verwendet Node 24, `npm ci` und Vite. Das fertige Frontend-Image liefert statische Dateien aus. Nginx leitet `/api` über das interne Docker-Netz an `backend:8000` weiter. Der Backend-Container startet mit Python 3.13, `flask --app app init-db` und anschließend Gunicorn ohne Debug-Modus. Erst nach erfolgreichem Statuscheck startet das Frontend. Sein Healthcheck prüft Startseite und API über Nginx.

Die SQLite-Datei liegt im benannten Volume `sqlite_data` unter `/app/instance/finansea.db`. Die lokale Datei in `backend/instance` wird weder eingebunden noch kopiert. Die Initialisierung ergänzt fehlende Tabellen. Für Änderungen bestehender Tabellen sind später Migrationen nötig.

Ohne Konfiguration gilt SQLite. Optional überschreibt `DATABASE_URL` die SQLAlchemy-URL. Für eine andere SQLite-Datei im Volume eignet sich beispielsweise `sqlite:////app/instance/demo.db`. Keine Zugangsdaten ins Repository schreiben. Für Azure sind der interne Backend-Hostname, die DNS-Auflösung in Nginx, HTTPS, persistenter Speicher und die sichere Übergabe der Konfiguration anzupassen. Eine externe Datenbank benötigt einen passenden Treiber und Netzwerkzugriff aus dem derzeit isolierten Backend-Netz. Vor mehreren Backend-Instanzen eine verwaltete Datenbank einplanen.

## Optional entwickeln ohne Docker

- Python 3 mit `pip`
- Node.js mit `npm`

## Backend starten

Im Projektverzeichnis:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m flask --app app init-db
python app.py
```

Der Befehl `init-db` legt fehlende Tabellen an, ohne vorhandene Daten zu löschen. Die lokale Datenbank wird unter `backend/instance/finansea.db` gespeichert und durch `.gitignore` von Git ausgeschlossen. Das Backend läuft anschließend standardmäßig unter `http://127.0.0.1:5000` und startet ohne Debug-Modus.

Die Datenbank kann aus dem Projektstamm auch direkt mit der vorhandenen virtuellen Umgebung initialisiert werden:

```powershell
.\backend\.venv\Scripts\python.exe -m flask --app backend.app init-db
```

Für die lokale Entwicklung kann der Debug-Modus ausdrücklich aktiviert werden:

```powershell
$env:FLASK_DEBUG = "1"
python app.py
```

Nach der Entwicklung kann die Variable mit `Remove-Item Env:FLASK_DEBUG` wieder entfernt werden.

## Frontend starten

In einem zweiten Terminal im Projektverzeichnis:

```powershell
cd frontend
npm ci
npm run dev
```

Die von Vite angezeigte Adresse im Browser öffnen. Während der lokalen Entwicklung leitet Vite Anfragen an `/api` an das Flask-Backend weiter.

## Prüfungen

Backend-Tests mit isolierten SQLite-Datenbanken im Speicher und in einem temporären Projektunterordner sowie ausschließlich fiktiven Daten:

```powershell
.\backend\.venv\Scripts\python.exe -m pytest backend\tests
```

Frontend-Prüfungen:

```powershell
npm run lint --prefix frontend
npm run build --prefix frontend -- --emptyOutDir=false
```
