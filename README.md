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

Das Terminal geöffnet lassen. In einem zweiten Terminal zeigt `docker compose ps` nach dem Start für beide Dienste `healthy`. Unter [localhost:8080](http://localhost:8080) erscheint die Anmeldung. [Die Status-API](http://localhost:8080/api/status) bleibt für die Healthchecks öffentlich. Nach dem Login zeigt das Dashboard den Backend-Status. Die drei Kennzahlen sind Platzhalter.

### Erster Zugang für Artur, Marius und die Vorführung

Der Start erzeugt keine Benutzer. Nur für die lokale Demo im zweiten Terminal im Projektordner ausführen.

```powershell
docker compose exec backend flask --app app demo-users
```

Für jedes fehlende Konto zweimal ein eigenes Passwort mit 15 bis 128 Zeichen eingeben. Die Eingabe bleibt unsichtbar. Ausschließlich fiktive Testdaten verwenden und keine Passwörter ins Repository oder in die Befehlszeile schreiben. Bereits vorhandene Konten bleiben einschließlich ihrer Passwörter und Rollen unverändert.

| E-Mail | Berechtigung |
| --- | --- |
| `admin@example.com` | Administrator, zusätzlich Menü „Benutzer“ |
| `artur@example.com` | Berater |
| `marius@example.com` | Berater |

1. Mit dem selbst vergebenen Admin-Passwort anmelden. Unter „Benutzer“ Konten anlegen, bearbeiten, deaktivieren, reaktivieren oder das Passwort eines anderen Kontos zurücksetzen.
2. Abmelden und mit einem der beiden Beraterkonten anmelden. „Mein Profil“ zeigt die eigenen Daten. Zum Passwortwechsel bisheriges und neues Passwort eingeben und erneut anmelden.
3. Ein vergessenes Beraterpasswort kann ein Admin neu setzen. Der Demo-Befehl ist kein Wiederherstellungsverfahren. Für den Verlust des letzten Admin-Passworts gibt es noch keinen automatisierten Wiederherstellungsweg.

### Sitzungen und Betrieb

Die sieben manuellen Abnahmeschritte für Auftrag 005 sind im [Projekttagebuch](PROJEKTTAGEBUCH.md) dokumentiert. Artur hat alle bestanden. Marius’ persönliche Abnahme steht aus.

- Die Anmeldung nutzt ein signiertes HttpOnly-Cookie mit SameSite=Lax und eine höchstens acht Stunden gültige Datenbanksitzung. Nach fünf Fehlversuchen pro Adresse des Kontos oder 30 pro Quell-IP innerhalb von 15 Minuten können weitere Anmeldungen zeitweise HTTP 429 erhalten. Bei gemeinsam genutzten Netzadressen kann dies mehrere Nutzer betreffen.
- Ohne `SECRET_KEY` erzeugt jeder Backend-Prozess einen zufälligen Schlüssel. Für den lokalen Betrieb mit einem Gunicorn-Worker reicht dies aus. Nach einem Neustart die Seite neu laden und erneut anmelden. Für mehrere Prozesse oder Azure einen gemeinsamen, dauerhaft verwalteten Zufallsschlüssel mit mindestens 32 zufälligen Bytes über die Laufzeitumgebung bereitstellen. Keine echten Schlüssel in Compose oder Git hinterlegen.
- Lokal läuft HTTP. Erst für HTTPS `COOKIE_SECURE=true` setzen. `TRUST_NGINX=true` gilt für das isolierte Compose-Backend, vor dem Nginx den Client-IP-Header überschreibt. Bei direktem Flask-Zugriff ausgeschaltet lassen. Für Azure die Proxy-Kette erneut prüfen.
- Beim Upgrade von Auftrag 004 ergänzt `init-db` die Tabellen `login_sessions` und `login_failures`. Die vier bestehenden Tabellen werden unverändert weiterverwendet. Das Volume beibehalten. Diese additive Änderung erfordert keine Spaltenänderung.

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
python -m flask --app app demo-users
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
npm test --prefix frontend
npm run build --prefix frontend -- --emptyOutDir=false
```
