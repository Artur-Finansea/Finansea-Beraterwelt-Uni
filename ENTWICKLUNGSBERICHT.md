# Finansea-Beraterwelt – Übergabe an ChatGPT

## 14.12.2026 – Auftrag 005 · Persönliche Abnahme

Artur bestätigte alle sieben manuellen Prüfschritte zur Anmeldung, Abmeldung und Rollentrennung. Marius’ persönliche Abnahme steht aus. Das [Abnahmeprotokoll](PROJEKTTAGEBUCH.md) ergänzt die automatisierten Tests. Auf Basis von `231acbb` wurde das Dashboard hinter eine Anmeldung gestellt. Der erste Zugang wird ausdrücklich mit `docker compose exec backend flask --app app demo-users` eingerichtet. Siehe [Startanleitung](README.md) und [Rollenmatrix](PROJECT.md).

### API und Sitzungsablauf

| Methode und Pfad | Eingabe oder Rückgabe | Zugriff |
| --- | --- | --- |
| GET `/api/auth/csrf` | `csrf` für den Header `X-CSRF-Token` | Auch vor der Anmeldung |
| POST `/api/auth/login` | `email`, `password` → `user`, neues `csrf` und Cookie | Aktiviertes Konto |
| GET `/api/auth/me` | `user` mit ID, Name, E-Mail, Rolle und Aktivstatus | Eigene Sitzung |
| POST `/api/auth/logout` | Leeres JSON-Objekt, HTTP 204 | Eigene Sitzung |
| POST `/api/auth/change-password` | `current_password`, `new_password`, HTTP 204 | Eigenes Konto |
| GET `/api/users` | `users` ohne Passwort-Hashes | Admin |
| POST `/api/users` | `full_name`, `email`, `password`, optional `role` und `is_active` | Admin |
| PATCH `/api/users/<id>` | Teilmenge von `full_name`, `email`, `role`, `is_active` | Admin |
| POST `/api/users/<id>/reset-password` | `new_password`, HTTP 204 | Admin für andere Konten |

React holt vor jedem Schreibzugriff den CSRF-Wert und sendet JSON mit dem passenden Header. Flask vergleicht den Wert mit der signierten Sitzung. Das Cookie enthält eine zufällige Sitzungskennung. Nur deren SHA-256-Prüfwert steht mit Nutzer-ID und Ablaufzeit in der Sitzungstabelle. Passwort-Hashes erzeugt separat Werkzeug. Beim Logout wird eine Sitzung widerrufen, bei Passwort-, Rollen-, E-Mail- oder Aktivitätsänderungen alle Sitzungen des betroffenen Kontos. Die Oberfläche prüft den Zugang bei erneutem Fensterfokus und regelmäßig alle 30 Sekunden. Das Backend prüft jede geschützte Anfrage sofort.

### Prüfung und Einschränkungen

16 Backend-Tests bestanden in 10,02 Sekunden. Drei Frontend-Tests, Oxlint, Vite-Build, pip-Abhängigkeitsprüfung, Compose-Konfiguration und Nginx-Prüfung erfolgreich. Im isolierten Compose-Projekt funktionierten der Admin- und Beraterablauf im Browser, einschließlich Kontoneuanlage, Deaktivierung und Reaktivierung, Passwortreset, Passwortwechsel und erneuter Anmeldung. Der letzte Proxy-Abgleich wurde anschließend per HTTP geprüft. Das reguläre Projekt lieferte HTTP 200 für die Startseite und ohne Login HTTP 401 für die Profil-API.

Der Admin vergibt beim Reset ein neues Passwort. Ein erzwungener Wechsel beim nächsten Login und ein Wiederherstellungsverfahren für den letzten Administrator sind offen. Die letzte Admin-Rolle wird unter SQLite durch eine vor der Prüfung reservierte Schreibtransaktion geschützt. Bei einem Wechsel auf eine andere Datenbank muss die Sperrstrategie angepasst werden. Die Fehlversuchsgrenzen gelten pro Konto und Quelladresse. Ein gemeinsamer Proxy kann mehrere Nutzer betreffen. Kein Azure- oder echter HTTPS-Test, keine neue Kundenverwaltung. Als Nächstes Rechte für Kundenzuordnungen abstimmen.

### Technische Quellen

Für die Umsetzung herangezogen wurden die [Flask-Hinweise zu Cookies](https://flask.palletsprojects.com/en/stable/web-security/), die [OWASP-Empfehlungen zur Anmeldung](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html) und der [OWASP-Leitfaden zum CSRF-Schutz](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html).

## Archiv · Stand von Auftrag 004 vor Einführung der Anmeldung

**Nachtrag vom 14.12.2026.** Auftrag 004 ist als [231acbb](https://github.com/Artur-Finansea/Finansea-Beraterwelt-Uni/commit/231acbbc93526bf82c2fe0555378e088f0c1ccc8) auf GitHub veröffentlicht. Der isolierte Compose-Start aus dem frischen GitHub-Klon war erfolgreich. Beide Dienste waren gesund, die API lieferte HTTP 200 und das separate Volume enthielt vier leere Tabellen. Die Angaben zum offenen Checkout und Git-Stand im folgenden Bericht beziehen sich auf die Zeit vor der Veröffentlichung. [Prüfprotokoll im Projekttagebuch](PROJEKTTAGEBUCH.md)

**14. Dezember 2026 · Artur und Marius · Internet-Technologien in der Praxis**

Das genehmigte Uni-Projekt ist ein lokal lauffähiger Prototyp. React kann den Flask-Status anzeigen. Für Versicherungsberater fehlt noch der vollständige Ablauf von der Anmeldung bis zur dokumentierten Beratung. **Auftrag 004 ist lokal umgesetzt und getestet.** Beide Dienste laufen unter Docker Desktop. Die [Startanleitung](README.md) beschreibt den Betrieb.

## Git und Zusammenarbeit

Im [Repository](https://github.com/Artur-Finansea/Finansea-Beraterwelt-Uni) gibt es zum Prüfzeitpunkt einen Commit. Artur Akhmetov hat am 12.11.2026 „Initialer Stand der Finansea-Beraterwelt“ veröffentlicht. Lokales `main`, `origin/main` und der direkt mit `git ls-remote --heads origin` abgefragte GitHub-Branch `main` zeigen auf `f3f7c376b8deffe1b6c391b898f2849a96e883d1`. GitHub meldete keine weiteren Branches.

Vor der ersten Bestandsaufnahme gab es keine Änderungen an versionierten Dateien und keine vorgemerkten Änderungen. Nur `package.json` und `package-lock.json` im Hauptordner waren unversioniert. Auf GitHub waren keine weiteren Änderungen von Marius sichtbar. Lokale Arbeit auf seinem Rechner oder in einem Fork lässt sich damit nicht ausschließen. Vor dem nächsten Entwicklungsschritt erneut abgleichen.

## Was der Code bereits leistet

### Backend und Datenbank

`backend/app.py` enthält die Flask-Anwendungsfabrik, SQLAlchemy-Modelle, Routen und das CLI-Kommando `init-db`. Dieses legt fehlende Tabellen in `backend/instance/finansea.db` an. Es führt keine Migration bestehender Tabellen durch. SQLite prüft Fremdschlüssel pro Verbindung. Standardmäßig arbeitet Compose mit einem separaten Volume. Die Spaltennamen aller vier lokalen Tabellen stimmen mit den Modellen überein. Für diesen Abgleich wurden nur Schema-Informationen lesend abgefragt.

| Modell | Bereits abgebildet | Grenze |
| --- | --- | --- |
| `User` | Name, eindeutige E-Mail, Passwort-Hash, Aktivstatus, Rollen `admin` und `berater` | Der Rollenwert allein regelt keinen Zugriff. Login, Sitzungen und Benutzerverwaltung fehlen. |
| `Customer` | Name, E-Mail, Telefon, Pflichtzuordnung zu einem Nutzer, Archivkennzeichen | Keine Kunden-API oder Eingabeoberfläche. Der Fremdschlüssel prüft die Rolle des Nutzers nicht. |
| `Consultation` | Kunde, Berater, Erstgespräch oder Beratung, Termin, Betreff, Notizen und Status | Erfassung und chronologischer Verlauf fehlen. Die zulässige Beraterzuordnung ist fachlich zu klären. |
| `Task` | Titel, Beschreibung, Fälligkeit, Status, Priorität, Ersteller, Zuständiger und optionaler Kunde | Keine Aufgabenverwaltung. Regeln für Status und Priorität sind noch festzulegen. |

Die Datenbank verhindert das Löschen referenzierter Nutzer und von Kunden mit Beratungen. Bei Aufgaben kann der Kundenbezug bei einer Kundenlöschung auf `NULL` gesetzt werden. Das sind Datenbankregeln. Es gibt keine Lösch-Endpunkte.

### Schnittstelle und Oberfläche

- `GET /` liefert einen Begrüßungstext. `GET /api/status` ist der einzige fachlich definierte JSON-Endpunkt. Er liefert `projekt`, `status` und die feste Versionsangabe `1.0`. Er prüft keine Datenbankverbindung. Flask registriert zusätzlich die Standardroute für statische Dateien.
- `frontend/index.html` und `src/main.jsx` starten React im Strict Mode. `src/App.jsx` enthält die einzige eigene React-Komponente. Sie lädt Bootstrap-CSS, ruft den Status ab und zeigt Lade-, Erfolgs- oder Fehlertext. `src/index.css` setzt Mindesthöhe und Mindestbreite.
- Die drei Karten für aktive Kunden, Beratungen und offene Aufgaben zeigen immer **0**, unabhängig vom Datenbestand. Es fehlen Navigation zwischen Fachansichten, Formulare, dynamische Kennzahlen und sämtliche fachlichen API-Aufrufe.

## Auftrag 004 – Architektur und Betrieb

Im Projektstamm entweder `docker-compose up --build` oder `docker compose up --build` ausführen. [Dashboard](http://localhost:8080) und [Status](http://localhost:8080/api/status) teilen sich eine Adresse. Strg+C beendet den Vordergrundbetrieb. Im Hintergrund mit `docker compose stop` anhalten und mit `docker compose start` fortsetzen. Nach `docker compose down` erneut mit `up --build` starten. Das Volume erhalten und auf die Option `-v` verzichten.

- Backend mit Python 3.13 als unprivilegierter Benutzer. Die Tabelleninitialisierung muss vor dem Gunicorn-Start erfolgreich sein. Der Container veröffentlicht keinen Host-Port. Der Statuscheck prüft die HTTP-Erreichbarkeit, keine laufende Datenbankabfrage.
- Node 24 installiert die Abhängigkeiten aus dem Lockfile mit `npm ci`. Nur der fertige Build und die Webserverkonfiguration gelangen ins Nginx-Image. Der Vite-Proxy bleibt für die lokale Entwicklung erhalten.
- Compose wartet auf ein gesundes Backend. Nginx löst den Dienstnamen im internen Docker-Netz auf und reicht den API-Pfad unverändert weiter. Nur das Frontend bindet `127.0.0.1:8080`. Der zweite Healthcheck prüft HTML und API über Nginx.
- `sqlite_data` speichert die Daten unter `/app/instance`. Die optionale Variable `DATABASE_URL` steuert SQLAlchemy. Die getrennten Build-Kontexte schließen lokale Installationen und Datenbanken aus. Es gibt keine Bind-Mounts auf lokale Entwicklungsordner.

## Durchgeführte Prüfungen am 14.12.2026

| Prüfung | Beobachtung |
| --- | --- |
| Docker Desktop 4.102.0, Engine 29.10.1, Linux amd64 | Engine außerhalb der eingeschränkten Ausführungsumgebung erreichbar |
| `docker compose version` und `docker-compose version` | Beide v5.8.1. Beide Varianten von `config -q` erfolgreich |
| `docker compose up --build -d --wait` und `docker-compose up --build -d --wait` | Erster Build und zweiter Start mit Cache erfolgreich. Beide Dienste gesund, nur Frontend-Port veröffentlicht |
| Laufzeitprüfung | Python 3.13.18, Flask-Debug aus, `nginx -t` erfolgreich |
| HTTP und Browser | GET auf / und /api/status jeweils 200. Browser zeigte „Backend läuft erfolgreich“ und alle drei Dashboard-Karten |
| Isolierter Persistenztest | Fiktiven Nutzer im eigenen Compose-Projekt `finansea-test-51f02af7` in `/app/instance/test.db` gespeichert. Nach `restart` und anschließend `up --force-recreate` jeweils die E-Mail per SQLAlchemy erfolgreich geprüft. Testprojekt heruntergefahren, separates Testvolume erhalten |
| `.\backend\.venv\Scripts\python.exe -m pytest backend/tests -q` | 5 von 5 bestanden in 1,79 Sekunden. Status, Tabellen und Fremdschlüssel, Beziehungen, wiederholte Initialisierung und neuer Dateidatenbanktest |
| `pip check` in der virtuellen Umgebung | Keine defekten Abhängigkeiten |
| `npm.cmd run lint --prefix frontend` und `npm.cmd run build --prefix frontend -- --emptyOutDir=false` | Oxlint Exitcode 0, Vite erfolgreich mit 17 Modulen. Container-Build ebenfalls erfolgreich |

Beim ersten Lauf des neuen Tests blockierte eine offene SQLite-Verbindung das Aufräumen unter Windows. Der Test gibt die Sitzung nun vor dem Schließen des Verbindungspools frei. Die isolierte Testdatei des ersten Laufs liegt außerhalb der Anwendungsdatenbank unter `backend/tmpsmgmh2uc/data/test.db` und ist von Git ausgeschlossen.

## Geänderte Dateien

- Neu sind `docker-compose.yml`, `backend/Dockerfile`, `backend/.dockerignore`, `frontend/Dockerfile`, `frontend/.dockerignore` und `frontend/nginx.conf`.
- Angepasst wurden `backend/app.py`, `backend/requirements.txt` und `backend/tests/test_database.py`. Testpasswörter werden zur Laufzeit erzeugt. Die React-Komponenten blieben unverändert.
- Aktualisiert wurden `README.md`, `PROJECT.md`, `ROADMAP.md`, `CHANGELOG.md` und dieser Bericht. Keine Commits oder Pushes. Die zuvor angelegten Projektdokumente sind weiterhin unversioniert.

## Grenzen und nächste Schritte

Der Test erfolgte im lokalen Arbeitsordner mit installierten Entwicklungswerkzeugen. Der Docker-Build verwendet eigene Laufzeiten. Ein zweiter Rechner ohne Python und Node.js und ein frischer GitHub-Checkout wurden nicht getestet. Der veröffentlichte Commit enthält noch keine Docker-Dateien. Die Python-Versionsbereiche und Image-Tags erlauben spätere Updates. Für exakt identische Builds wären feste Paketversionen und Image-Digests erforderlich.

Die doppelte Bootstrap- und Popper-Installation im Hauptordner bleibt unberührt und gehört nicht zur Abgabe. Eine automatisierte React-Testsuite fehlt. Für Azure müssen die Docker-spezifische DNS-Auflösung, interne Adressen, HTTPS und die Speicherstrategie angepasst werden. Eine externe Datenbank benötigt einen Treiber und eine erlaubte Netzwerkverbindung. Es wurde nichts online bereitgestellt.

**Nächster Entwicklungsauftrag** ist die Festlegung der Rechte für `admin` und `berater`, danach Anmeldung, Abmeldung und serverseitige Zugriffstests mit fiktiven Konten. Nach Freigabe und Veröffentlichung den Seminarstart aus einem frischen Checkout wiederholen.
