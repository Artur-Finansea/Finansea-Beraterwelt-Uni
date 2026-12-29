# Projekttagebuch der Finansea-Beraterwelt

**Modul** Internet-Technologien in der Praxis · **Projektteam** Artur und Marius

Das Team entwickelt eine webbasierte Plattform für Versicherungsberater. Die ersten drei Einträge wurden am 14.12.2026 rückblickend aus Git, den Projektunterlagen und dem Auftragsverlauf erstellt. Das Commit-Datum belegt den Zeitpunkt der Versionierung. Beginn, Dauer und genaue Aufteilung der Arbeiten lassen sich daraus nicht ableiten. Die Nummer 004 wurde im Auftrag genannt. Für frühere Arbeiten sind keine einzelnen Auftragsnummern belegt.

## 12.11.2026 – Erster veröffentlichter Projektstand (Rückblick)

**Aufgabe, Ausgangslage und Ziel.** Laut [Projektkonzept](PROJECT.md) soll die Anwendung Kunden, Gespräche und Aufgaben für Versicherungsberater zusammenführen. Der erste verfügbare Git-Stand zeigt das technische Grundgerüst. Ein früherer Projektstand und der genaue Wortlaut des ursprünglichen Arbeitsauftrags sind nicht dokumentiert.

**Umsetzung und technische Entscheidungen.** React stellt ein Bootstrap-Dashboard dar. Flask liefert eine Begrüßung und einen JSON-Status. SQLAlchemy bildet Nutzer, Kunden, Gespräche und Aufgaben in SQLite ab. Eine Aufgabe kann auch ohne Kundenbezug existieren. Dadurch lassen sich interne Tätigkeiten und kundenbezogene Aufgaben mit demselben Modell darstellen.

**Codebeispiel** aus `frontend/vite.config.js` im ersten Commit

```js
proxy: {
    '/api': 'http://127.0.0.1:5000'
}
```

Der lokale Vite-Server leitet Anfragen an Flask weiter. React kann dadurch mit `fetch('/api/status')` eine relative Adresse verwenden. Derselbe Aufruf funktioniert später auch mit Nginx.

**Probleme und Lösungswege.** Konkrete Fehler während der Erstentwicklung sind nicht dokumentiert. Der Code behandelt eine fehlgeschlagene Statusabfrage mit der Anzeige „Backend nicht erreichbar“. Die drei Kennzahlen sind feste Platzhalter.

**Dateien.** Der [Commit f3f7c37](https://github.com/Artur-Finansea/Finansea-Beraterwelt-Uni/commit/f3f7c376b8deffe1b6c391b898f2849a96e883d1) enthält die vollständige Liste der 20 Dateien. Dazu zählen `backend/app.py`, `backend/requirements.txt`, `backend/tests/test_database.py`, `frontend/src/App.jsx`, `frontend/src/main.jsx`, `frontend/src/index.css`, Vite- und npm-Konfiguration, HTML, Grafiken, README- und Git-Ausschlussdateien.

**Tests.** Vier Backend-Tests sind im Commit enthalten. Ob sie am 12.11. ausgeführt wurden und mit welchem Ergebnis, ist nicht belegt. Der nächste Eintrag dokumentiert die spätere Prüfung.

**Beiträge und KI-Einsatz.** Git führt Artur Akhmetov als Autor des Commits. Die Urheberschaft einzelner Dateien, weitere Beiträge von Marius und ein eventueller KI-Einsatz bei der Ersterstellung sind aus dem Commit nicht ableitbar.

**Ausarbeitung und Präsentation.** Das Datenmodell eignet sich zur Erklärung der Beziehungen zwischen Beratern, Kunden und Gesprächen. In der Demo lässt sich am Statusfeld zeigen, welche Information bereits aus dem Backend kommt.

**Damals offen.** Anmeldung, Rechteprüfung, fachliche API-Endpunkte, dynamische Kennzahlen und gemeinsamer Anwendungsstart.

## 14.12.2026 – Bestandsaufnahme und Projektplanung (Rückblick)

**Aufgabe, Ausgangslage und Ziel.** Vor weiteren Funktionen sollte der vorhandene Prototyp geprüft werden. Zu klären war insbesondere, welche Seminaranforderungen bereits erfüllt waren und welche Änderungen auf GitHub vorlagen.

**Ergebnis und Entscheidung.** Die Analyse unterschied zwischen vorhandenen Datenmodellen und tatsächlich bedienbaren Funktionen. Das Dashboard konnte nur den Backend-Status abrufen. Docker erhielt Vorrang vor der Anmeldung, weil der Professor den Start mit einem Compose-Befehl verlangt. Es wurden keine fachlichen Funktionen ergänzt.

**Problem und Lösungsweg.** Bootstrap 5.3.9 und Popper 2.11.8 waren doppelt installiert. Die Modulauflösung bestätigte, dass React Bootstrap aus `frontend/node_modules` lädt. Die versehentliche Installation im Hauptordner blieb erhalten. Docker war bei dieser ersten Prüfung im Suchpfad nicht verfügbar.

**Geprüfter Ausschnitt** aus `frontend/src/App.jsx`

```jsx
<p className="h2">0</p>
<p className="text-muted">
    Aktive Kunden
</p>
```

Die feste Null kann auch dann erscheinen, wenn die Datenbank Kunden enthält. Sie ist daher kein Nachweis für einen leeren Kundenbestand.

**Dateien.** Neu entstanden `AGENTS.md`, `PROJECT.md`, `ROADMAP.md`, `CHANGELOG.md` und `ENTWICKLUNGSBERICHT.md`. Der Build erzeugte die ignorierten Frontend-Ausgaben erneut.

**Tests.** Laut ursprünglichem Analysebericht und [Änderungsprotokoll](CHANGELOG.md) bestanden alle vier Backend-Tests. Die Prüfausgabe nennt 1,72 Sekunden. `pip check`, Oxlint und Vite-Build waren erfolgreich. Der Flask-Testclient erhielt für beide eigenen GET-Routen HTTP 200. Die Spaltennamen der vier lokalen Tabellen stimmten mit den Modellen überein. Docker- und Browserprüfung standen zu diesem Zeitpunkt aus.

**Beiträge und KI-Einsatz.** Im Auftrag wurden Anforderungen und Grenzen vorgegeben. Codex analysierte den Code, prüfte Git und das Datenbankschema, führte die Prüfungen aus und erstellte die Dokumentation. Ein individueller Anteil von Artur oder Marius an dieser Analyse ist nicht gesondert belegt.

**Ausarbeitung und Präsentation.** Die Gegenüberstellung von Anforderung, Datenmodell und nutzbarer Oberfläche begründet die Priorisierung. Die statische Kundenkarte ist ein anschauliches Beispiel dafür, warum eine sichtbare Oberfläche allein keine abgeschlossene Funktion belegt.

**Damals offen.** Docker einrichten, beide Dienste gemeinsam starten und den Datenerhalt nach einem Neustart nachweisen.

## 14.12.2026 – Auftrag 004 · Docker-Integration (Rückblick)

**Aufgabe, Ausgangslage und Ziel.** Flask und Vite mussten zunächst getrennt gestartet werden. Nach der im Auftragsverlauf gemeldeten Einrichtung von Docker Desktop, WSL 2 und Compose sollte ein einziger Befehl für die Seminarvorführung genügen.

**Umsetzung und Entscheidungen.** Node 24 installiert mit `npm ci` die im Lockfile festgelegten Abhängigkeiten und baut React. Nginx liefert die fertigen Dateien aus und leitet API-Anfragen an Gunicorn weiter. Dadurch benötigt der Browser nur eine Adresse. Nur Nginx veröffentlicht einen Port auf dem lokalen Rechner. Das Backend startet unter Python 3.13 ohne Debug-Modus, nachdem fehlende Tabellen angelegt wurden.

**Konfigurationsausschnitt** aus dem Backend-Dienst in `docker-compose.yml`

```yaml
volumes:
  - sqlite_data:/app/instance
networks: [internal]
```

Das Volume bewahrt die SQLite-Datei unabhängig vom Lebenszyklus des Containers auf. Die lokale Entwicklungsdatenbank bleibt getrennt. Über `DATABASE_URL` kann die Datenbankverbindung später angepasst werden. Eine externe Datenbank für Azure würde zusätzlich einen Treiber und Netzwerkzugriff benötigen.

**Problem und Lösungsweg.** Beim ersten Lauf des neuen Python-Tests hielt eine offene Sitzung unter Windows die temporäre SQLite-Datei gesperrt. Vier Tests bestanden, einer scheiterte beim Aufräumen. In `backend/tests/test_database.py` wird die Sitzung jetzt vor dem Schließen des Verbindungspools freigegeben.

```python
db.session.remove()
db.engine.dispose()
```

**Dateien.** Neu waren `docker-compose.yml`, je ein `Dockerfile` und eine `.dockerignore` in `backend` und `frontend` sowie `frontend/nginx.conf`. Änderungen betrafen `backend/app.py`, `backend/requirements.txt`, `backend/tests/test_database.py`, `README.md`, `PROJECT.md`, `ROADMAP.md`, `CHANGELOG.md` und `ENTWICKLUNGSBERICHT.md`.

**Tests.** Der [Entwicklungsbericht](ENTWICKLUNGSBERICHT.md) und die Prüfausgaben zu Auftrag 004 dokumentieren folgende Ergebnisse.

| Prüfung | Beobachtung |
| --- | --- |
| Backend nach Korrektur | 5 von 5 Tests in 1,79 Sekunden bestanden. `pip check` ohne gemeldete Konflikte |
| Frontend | Lint und lokaler Build erfolgreich. Container-Build mit `npm ci` erfolgreich |
| Compose | Beide Schreibweisen in Version 5.8.1 geprüft. Konfiguration gültig und Start mit `up --build -d --wait` erfolgreich. Beide Dienste meldeten `healthy` |
| HTTP und Browser | Startseite und Status-API jeweils HTTP 200. Das Dashboard zeigte „Backend läuft erfolgreich“ |
| Persistenz | Fiktiver Nutzer in separatem Testvolume nach Neustart und nach Neuerstellung des Backend-Containers per Datenbankabfrage bestätigt |
| Unveränderte Dateien | SHA-256-Prüfsummen der lokalen Datenbank und beider npm-Paketdateien im Hauptordner vor und nach der Umsetzung identisch |

**Beiträge und KI-Einsatz.** Die Einrichtung der Docker-Umgebung wurde auf Nutzerseite als abgeschlossen gemeldet. Eine namentliche Zuordnung dieser Einrichtung ist im Auftrag nicht belegt. Codex erstellte die Containerkonfiguration, passte den Datenbankstart an, ergänzte den Test, korrigierte die Dateisperre und prüfte den Betrieb einschließlich Browseranzeige. Ein separater Git-Commit für Auftrag 004 lag beim Rückblick nicht vor.

**Ausarbeitung und Präsentation.** Die Trennung von Anwendung und Speicher lässt sich durch die Wiederholung der Datenbankabfrage nach einer Container-Neuerstellung demonstrieren. Für die Ausarbeitung erklärt der Test, weshalb ein erfolgreicher HTTP-Aufruf allein keinen Datenerhalt belegt.

**Offen.** Frischen Checkout nach Freigabe prüfen. Ein zweiter Rechner ohne lokale Entwicklungswerkzeuge wurde nicht getestet. Rollen und Anmeldung planen. Azure und Subdomain bleiben spätere Aufgaben.

## 14.12.2026 – Verbindliches Projekttagebuch einführen

**Aufgabe, Ausgangslage und Ziel.** Die bisherigen Berichte beschreiben den Projektstand. Für die schriftliche Ausarbeitung und Präsentation sollen auch frühere Entscheidungen, Lösungswege und Beiträge dauerhaft nachvollziehbar bleiben.

**Ergebnis und Begründung.** Die Entwicklungsregeln verlangen nach jedem Auftrag einen neuen Eintrag am Dateiende. Korrekturen erfolgen als datierte Nachträge, damit der damalige Wissensstand erhalten bleibt. Es gab keine Änderung an der Anwendung.

**Problem und Lösungsweg.** Der einzige veröffentlichte Commit reicht für die Zuordnung aller Arbeitsschritte nicht aus. Deshalb wurden Git, Auftragstexte, protokollierte Prüfausgaben, [Änderungsprotokoll](CHANGELOG.md) und [Entwicklungsbericht](ENTWICKLUNGSBERICHT.md) getrennt ausgewertet. Fehlende Nachweise sind ausdrücklich gekennzeichnet.

**Dateien und relevanter Regelauszug.** Neu ist `PROJEKTTAGEBUCH.md`. Geändert wurden `AGENTS.md`, `ROADMAP.md` und `CHANGELOG.md`. Für diesen Dokumentationsauftrag ist kein Anwendungscode relevant. Aus `AGENTS.md` gilt insbesondere folgende Regel.

> Bestehende Einträge niemals überschreiben, kürzen oder umsortieren.

**Prüfungen.** Vor dem Anlegen war keine Tagebuchdatei vorhanden. Die lokale Historie und die GitHub-Abfrage ergaben denselben Stand `f3f7c37` auf `main`. GitHub meldete keine weiteren Branches. Für diese Dokumentationsänderung wurden keine Anwendungstests wiederholt.

**Beiträge und KI-Einsatz.** Die Pflichtangaben und die Vorgabe zur unveränderten Aufbewahrung stammen aus dem aktuellen Auftrag. Codex wertete die vorhandenen Quellen aus und formulierte die Regeln sowie die Rückblicke. Zusätzliche individuelle Teamleistungen sind für diesen Auftrag nicht dokumentiert.

**Ausarbeitung und Präsentation.** Die Einträge liefern eine Chronologie für die Methodik und konkrete Beispiele für Fehlerbehebung und Qualitätssicherung. Die getrennte Dokumentation von Teambeiträgen und KI-Unterstützung erleichtert die spätere Darstellung der Eigenleistung.

**Offen.** Künftig nach jedem Auftrag ergänzen. Wenn Artur oder Marius zusätzliche Nachweise zu früheren Beiträgen bereitstellen, diese mit Datum und Bezug zum jeweiligen Eintrag nachtragen.

## 14.12.2026 – Abnahme von Auftrag 004 und Vorbereitung des Git-Commits

**Aufgabe, Ausgangslage und Ziel.** Der Auftraggeber akzeptierte die Docker-Integration. Die lokal vorliegenden Änderungen sollen als gemeinsamer Stand zur Prüfung vorgelegt werden. Die Abnahme der Funktion und die Freigabe des Commits sind getrennte Entscheidungen.

**Umsetzung und technische Entscheidung.** Vor der Vormerkung war der Git-Index leer. Die vorgesehenen Projektdateien wurden einzeln ausgewählt. Die versehentlich angelegten npm-Dateien im Stamm waren bisher unversioniert und konnten beim pauschalen Hinzufügen ins Repository gelangen. Folgende Regeln in `.gitignore` begrenzen ihren Ausschluss auf den Projektstamm.

```gitignore
/package.json
/package-lock.json
```

Die entsprechenden Dateien in `frontend` bleiben für `npm ci` verfügbar. Ergänzende Regeln schließen auch Journal- und temporäre Begleitdateien der SQLite-Datenbank aus. Es gab keine neue Anwendungsfunktion.

**Dateien.** Für die Vorbereitung wurden `.gitignore`, `AGENTS.md`, `ROADMAP.md`, `CHANGELOG.md` und dieses Tagebuch aktualisiert. Der vorgesehene Commit umfasst außerdem die bereits beschriebenen Änderungen an Docker, Backend, Tests und Dokumentation.

**Prüfungen und Probleme.** Der erste Remote-Abruf scheiterte an der Namensauflösung in der eingeschränkten Umgebung. Die anschließende direkte Abfrage mit `git ls-remote --heads origin` bestätigte ausschließlich `main` auf `f3f7c37`, identisch mit dem lokalen Stand. Die Prüfung der 18 ursprünglich geänderten oder neuen Dateien ergab keine erkennbaren Zugangsdaten. Auffällige Zeichenfolgen waren Testnamen, fiktive E-Mail-Adressen, Commit-Verweise und npm-Prüfsummen. `git check-ignore` bestätigte die Ausschlüsse für Datenbanken, virtuelle Umgebung und Abhängigkeiten. `docker compose config -q` war erfolgreich. Die Anwendungstests aus Auftrag 004 wurden bei dieser Vorbereitung nicht wiederholt.

**Beiträge und KI-Einsatz.** Der Auftraggeber bestätigte die Abnahme und gab Commit-Nachricht und Ausschlüsse vor. Codex prüfte den Git-Stand und die Dateien, ergänzte Regeln und Dokumentation und bereitete die Dateiauswahl vor. Neue individuelle Entwicklungsbeiträge von Artur oder Marius sind aus diesem Abgleich nicht ableitbar.

**Ausarbeitung und Präsentation.** Der Vergleich zwischen den lokalen npm-Dateien und dem benötigten Frontend-Lockfile zeigt, wie das Team lokale Installationen von den für einen reproduzierbaren Build erforderlichen Dateien trennt.

**Offen.** Die Dateiliste zur Freigabe vorlegen. Vorgesehene Nachricht „Docker-Integration und reproduzierbare Bereitstellung implementiert“. Erst nach Zustimmung committen. Eine Veröffentlichung erfordert eine gesonderte Freigabe.

## 14.12.2026 – Auftrag 004 veröffentlichen und aus einem frischen Checkout starten

**Aufgabe und Ausgangslage.** Der Auftraggeber gab die 17 vorgemerkten Dateien zum Commit frei. Der Push auf `origin/main` war an einen unveränderten Remote-Stand und Konfliktfreiheit gebunden. Ziel war ein Start direkt aus dem veröffentlichten Stand bei weiterlaufender Anwendung auf Port 8080.

**Git-Ergebnis.** Vor dem Commit und unmittelbar vor dem Push zeigte GitHub ausschließlich `main` auf `f3f7c37`. Nach dem Commit war das Arbeitsverzeichnis sauber und der lokale Branch einen Commit voraus. Git bestätigte den regulären Fast-Forward ohne Force. Nach dem Push stimmten lokales HEAD, `origin/main`, die direkte GitHub-Abfrage und der frische Klon überein.

- [Commit 231acbbc93526bf82c2fe0555378e088f0c1ccc8](https://github.com/Artur-Finansea/Finansea-Beraterwelt-Uni/commit/231acbbc93526bf82c2fe0555378e088f0c1ccc8)
- Nachricht „Docker-Integration und reproduzierbare Bereitstellung implementiert“
- 17 Dateien mit 547 hinzugefügten und 12 entfernten Zeilen. Die vollständige Dateiliste steht im verlinkten Commit.

**Problem, Entscheidung und Lösung.** Port 8080 war bereits belegt. Im frischen GitHub-Klon unter `instance/checkout-004-231acbb` erhielt das Testprojekt `finansea-check-004-231acbb` einen eigenen Namen für Container, Netzwerke und Volume. Eine nur über die Standardeingabe übergebene Compose-Ergänzung ersetzte die Portliste aus `docker-compose.yml`. Der Checkout blieb unverändert.

```yaml
services:
  frontend:
    ports: !override
      - "127.0.0.1::80"
```

**Durchgeführte Prüfungen.** Der Aufruf mit `docker-compose`, separatem Projektnamen, beiden Konfigurationsquellen und `up --build -d --wait --wait-timeout 90` baute beide Images. Die Container meldeten jeweils `healthy`. Über den von Docker vergebenen Port 63551 lieferten Startseite, JavaScript, CSS und `/api/status` HTTP 200. Die API meldete „Backend läuft erfolgreich“. Die lesende Prüfung von `finansea-check-004-231acbb_sqlite_data` unter `/app/instance` bestätigte die vier leeren Tabellen users, customers, consultations und tasks.

Nach `down` ausschließlich für das Testprojekt liefen dieselben beiden ursprünglichen Container weiterhin mit Status `healthy`. Die API auf Port 8080 antwortete mit HTTP 200. Testvolume und ignorierter Klon blieben erhalten. Der Test nutzte dieselbe Docker-Installation. Die vorherigen Browser-, Persistenz- und Python-Tests wurden in diesem Schritt nicht wiederholt.

**Dateien, Beiträge und KI.** Der Auftraggeber erteilte die Freigaben und definierte die Isolation. Codex führte Git-Abgleich, Commit, Push, Klon, Docker- und HTTP-Prüfungen durch. Aus den Git-Ausgaben sind keine weiteren individuellen Teambeiträge für diesen Schritt ableitbar. Nach dem Push wurden `PROJEKTTAGEBUCH.md`, `ROADMAP.md`, `CHANGELOG.md` und `ENTWICKLUNGSBERICHT.md` lokal ergänzt. Keine neue Anwendungsfunktion.

**Ausarbeitung und Präsentation.** Die übereinstimmende Commit-ID belegt, welche Version geprüft wurde. Die leeren Tabellen zeigen, dass der veröffentlichte Stand ohne Übernahme der lokalen Datenbank startet. Das ist ein konkreter Nachweis für die Seminarabgabe auf der getesteten Umgebung.

**Offen.** Die nachträgliche Dokumentation braucht für einen weiteren Commit und Push eine neue Freigabe. Als nächster fachlicher Schritt stehen Rollen und Anmeldung an.

## 14.12.2026 – Auftrag 005 · Authentifizierung und Benutzerverwaltung

**Ausgangslage und Ziel.** Im Stand `231acbb` existierten Nutzer und Rollen als Datenmodell. Das Dashboard war frei erreichbar. Ziel war ein geschützter Zugang mit Benutzerverwaltung für Administratoren, eigenem Profil für Berater und einem reproduzierbaren Demo-Ablauf. Der GitHub-Abgleich zeigte denselben Commit wie lokal. Frühere Dokumentationsnachträge blieben erhalten.

**Umsetzung.** Flask stellt Anmeldung, Abmeldung, eigenes Profil und Passwortänderung sowie die administrative Liste, Anlage, Änderung, Deaktivierung, Reaktivierung und Passwortzurücksetzung bereit. Es gibt keine öffentliche Registrierung und keine Löschroute. Die Oberfläche zeigt beim Start das Login oder prüft eine vorhandene Sitzung. Das Dashboard behält die Statusanzeige und die drei Platzhalter. Für die Demo legt der CLI-Befehl `demo-users` nur fehlende Konten mit verdeckter Passwortabfrage an.

**Entscheidung für Sitzungen.** Der Browser und die API verwenden denselben Ursprung. Ein signiertes HttpOnly-Cookie reicht damit als Sitzungsnachweis. Der Browser muss keine Kennung über JavaScript dauerhaft speichern. Flask prüft die Kennung gegen eine widerrufbare Sitzung in SQLite. Nach einem Passwortwechsel werden auch Sitzungen anderer Browser beendet. Die maximale Dauer beträgt acht Stunden. Ein CSRF-Wert im zusätzlichen Anfrageheader schützt schreibende Zugriffe einschließlich Login und Logout.

**Code für die Präsentation.** Authentifizierung prüft die Identität. In `backend/auth.py` erzeugt Werkzeug beim Anlegen eines Kontos aus einem zufälligen Salt, dem Passwort und den Verfahrensparametern einen Hash. Beim Login prüft Werkzeug mit den gespeicherten Parametern, ob die Eingabe passt. Der Dummy-Hash ermöglicht auch für unbekannte Adressen eine vergleichbare Passwortprüfung.

```python
user.password_hash = generate_password_hash(data["password"])
```

```python
matches = check_password_hash(user.password_hash if user else dummy_hash, password)
```

Autorisierung entscheidet anschließend über den Zugriff. Dieser Ausschnitt aus dem wiederverwendbaren Dekorator prüft die aktuelle Datenbankrolle. Eine ausgeblendete Schaltfläche allein könnte direkte API-Aufrufe nicht verhindern.

```python
if admin and g.user.role != "admin":
    return error("Keine Berechtigung.", 403)
```

**Datenbank und Konflikte.** Der bestehende Befehl `init-db` erzeugt über `db.create_all()` die beiden zusätzlichen Tabellen `login_sessions` und `login_failures`. Bestehende Tabellen und Datensätze bleiben erhalten. Um parallele Änderungen am letzten aktiven Administrator unter SQLite zu koordinieren, beginnt die Schreibtransaktion vor Rollenprüfung und Zählung mit `BEGIN IMMEDIATE`. Bei einem Datenbankwechsel muss diese Logik überprüft werden.

**Aufgetretene Probleme.** Im ersten erweiterten Testlauf bestanden 13 von 14 Tests. Ein Löschversuch ohne CSRF-Header lieferte HTTP 403. Die korrigierte Testanfrage sendet ein gültiges Token und erreicht die Methodenprüfung mit HTTP 405. Zwei weitere Tests prüfen den Übergang vom alten Schema sowie das Secure-Attribut für HTTPS. Für das IP-Limit überschreibt Nginx den Quelladressheader. Nur hinter dem internen Proxy vertraut das Backend diesem Wert.

**Tatsächliche Prüfungen.**

| Prüfung | Beobachtung |
| --- | --- |
| Bestehende Tests und neue API-Tests | 16 von 16 bestanden in 10,02 Sekunden. Unter anderem Cookie-Wiederverwendung nach Logout, Loginfehler, Fehlversuchslimit, CSRF, Rollen, letzte Admin-Rolle, doppelte E-Mail und Sitzungswiderruf |
| Migration | Simuliertes altes Schema mit vier Tabellen zweimal initialisiert. Sechs Tabellen vorhanden und Anmeldung mit dem bisherigen Passwort erfolgreich |
| React und API-Client | Drei Tests bestanden. Maskierung und Ladezustand, rollenabhängige Navigation sowie CSRF-Header und Fehlerweitergabe |
| Werkzeuge | `pip check`, Oxlint, Vite-Build, `docker-compose config -q` und `nginx -t` erfolgreich |
| Isolierter Docker-Test | Leeres Volume ohne automatische Nutzer. CLI über den Flask-Testläufer im Container zweimal ausgeführt. Browser auf Port 49628 mit drei Demo-Konten und einem zusätzlich angelegten Testkonto |
| Browser | Admin angemeldet, Konto angelegt, deaktiviert, reaktiviert und Passwort zurückgesetzt. Als Berater ohne Admin-Menü angemeldet, eigenes Passwort geändert, erneut angemeldet und abgemeldet |
| Abschließender Proxy-Test | Nach der Anpassung des IP-Headers blieben beim erneuten Build alle vier Testkonten erhalten. Unbekannter Login mit CSRF ergab HTTP 401 auf Port 53681. Testpasswörter durch Zufallswerte ersetzt und isoliertes Projekt ohne Volume-Löschung heruntergefahren |
| Reguläres Compose-Projekt | Auf Port 8080 beide Dienste gesund, Startseite HTTP 200, Profil ohne Anmeldung HTTP 401. Vorhandenes Volume mit sechs Tabellen, null Konten |

**Geänderte Dateien.** Neu entstanden `backend/auth.py`, `backend/tests/test_auth.py`, `frontend/src/api.js` und `frontend/tests/auth.test.js`. Angepasst wurden `backend/app.py`, `backend/tests/test_database.py`, `backend/Dockerfile`, `backend/.dockerignore`, `docker-compose.yml`, `frontend/nginx.conf`, `frontend/package.json`, `frontend/src/App.jsx`, `frontend/src/main.jsx`, `frontend/src/index.css`, `README.md`, `PROJECT.md`, `ROADMAP.md`, `CHANGELOG.md`, `ENTWICKLUNGSBERICHT.md` und dieses Tagebuch.

**Beiträge und KI-Einsatz.** Der eingefügte Entwicklungsauftrag definierte Rollen, Umfang, Demo-Konten und Abnahmekriterien. Codex erstellte die Implementierung, wertete technische Quellen aus, führte Tests einschließlich Browserbedienung durch und dokumentierte die Ergebnisse. Zu einzelnen Beiträgen von Artur und Marius an Auftrag 005 liegen keine weiteren belegbaren Angaben vor. Die verwendeten Namen bezeichnen fiktive Demo-Konten.

**Ausarbeitung und Präsentation.** Eine Demonstration kann mit dem Rollenvergleich beginnen. Danach lässt sich an zwei Sitzungen desselben Kontos zeigen, warum serverseitiger Widerruf wichtig ist. Der automatisierte Test `test_password_change_ends_all_sessions` liefert dafür einen reproduzierbaren Nachweis.

**Offen.** Keine Veröffentlichung ohne Freigabe. Vor dem Onlinebetrieb HTTPS, gemeinsame Schlüsselverwaltung, vertrauenswürdige Proxy-Kette und Wiederherstellung des letzten Admin-Zugangs prüfen. Vor der Kundenverwaltung die fachlichen Zugriffsrechte klären.

## 14.12.2026 – Nachtrag zu Auftrag 005 · Persönliche Abnahme durch Artur

**Auftrag und Ausgangslage.** Nach der technischen Prüfung sollte die persönliche Abnahme dokumentiert und der Stand zur Veröffentlichung geprüft werden. Quelle ist Arturs Rückmeldung im Auftragsverlauf. Seine sieben manuellen Prüfungen waren erfolgreich.

| Arturs Prüfung | Ergebnis |
| --- | --- |
| Login-Seite wird korrekt angezeigt | Bestanden |
| Anmeldung als Administrator | Bestanden |
| Benutzerverwaltung erreichbar | Bestanden |
| Abmeldung | Bestanden |
| Anmeldung als Artur | Bestanden |
| Artur hat als Berater keinen Zugriff auf die Benutzerverwaltung | Bestanden |
| Falsches Passwort wird abgelehnt | Bestanden |

**Beiträge und offene Aufgaben.** Artur hat Auftrag 005 persönlich abgenommen. Marius’ persönliche Abnahme steht aus. Codex ergänzte diesen Nachtrag, README, Projektkonzept, Roadmap, Änderungsprotokoll und Entwicklungsbericht und prüfte den freigegebenen Git-Stand. Es gab keine neue Anwendungsfunktion.

**Technische Prüfung.** GitHub und der lokale Ausgangsstand stimmten auf `231acbb` überein. Nach einem DNS-Fehler in der eingeschränkten Umgebung gelang die direkte Remote-Abfrage. Erneut bestanden 16 Backend- und drei Frontend-Tests, Lint, Build und Compose-Konfigurationsprüfung. Für die Dateiauswahl wurden explizite Pfade verwendet, damit lokale Daten nicht mit veröffentlicht werden.

**Präsentation.** Der Vergleich zwischen Admin und Berater ergänzt den oben gezeigten Code `@required(admin=True)` in `backend/auth.py`. Die persönliche Prüfung der Oberfläche und der automatisierte direkte API-Test belegen unterschiedliche Ebenen der Zugriffskontrolle.

## 14.12.2026 – Veröffentlichung von 005 und Auftrag 006 · Digitale Kundenakte

**Git-Ausgangslage.** Der freigegebene [Commit 022361c4b5c5704223582d84c5ef16103693e5cb](https://github.com/Artur-Finansea/Finansea-Beraterwelt-Uni/commit/022361c4b5c5704223582d84c5ef16103693e5cb) zu Auftrag 005 wurde ohne Force von `231acbb` auf `origin/main` übertragen. Vorher wurden die 20 ausgewählten Dateien auf lokale Datenbanken und Zugangsdaten kontrolliert. GitHub und lokales HEAD stimmten anschließend überein. Das Arbeitsverzeichnis war vor Beginn von 006 sauber.

**Aufgabe und Ziel.** Die bestehende Kundentabelle hatte noch keine nutzbare Oberfläche. Auftrag 006 definiert die fachlichen Rechte und verlangt eine digitale Akte, die später mit Gesprächen und Aufgaben verbunden werden kann. Admins sehen alle Akten. Berater sehen ausschließlich eigene Kunden und dürfen keine Zuständigkeiten selbst ändern.

**Umsetzung und technische Entscheidungen.** Die bestehenden Kunden-IDs bleiben erhalten. SQLite berechnet die Kundennummer direkt aus der ID. So entstehen bei parallelen Anlagen keine konkurrierenden Berechnungen über die bisher größte Nummer. Ausschnitt aus `backend/app.py` im Modell Customer

```python
customer_number = db.Column(db.String(24), db.Computed("printf('K-%06d', id)", persisted=False))
```

Zusätzliche Felder erfassen Anrede, Geburtsdatum, Mobilfunknummer, Anschrift und Änderungszeitpunkt. Für die Migration werden vorhandene Spalten geprüft und fehlende hinzugefügt. Die Tabelle `advisor_changes` protokolliert neue Übergaben über Fremdschlüssel. Der aktuelle Berater steht in der Kundenakte, der frühere Gesprächsberater bleibt in der Beratung. Demo-Akten haben einen stabilen internen Schlüssel für wiederholbare Anlage.

**Codebeispiel zur Berechtigungsprüfung** aus `backend/customers.py`

```python
def visible():
    query = db.select(Customer)
    if g.user.role != "admin":
        query = query.where(Customer.advisor_id == g.user.id)
    return query
```

Liste, Suche, Zählung und Einzelzugriffe bauen auf dieser Abfrage auf. Eine fremde ID führt wie eine fehlende ID zu HTTP 404. Eine Benutzerrolle allein genügt damit nicht zum Zugriff auf eine beliebige Akte. POST legt an, GET liest und PATCH ändert einzelne Angaben. Die Archivierung ändert einen Wahrheitswert. Auf das physische Löschen wird zugunsten bestehender Verknüpfungen verzichtet.

**Probleme und Lösungen.** Die erste Lint-Prüfung meldete ein synchrones Zustandsupdate beim Nachladen und eine fehlende Hook-Abhängigkeit. Ladezustände werden beim Filtern und Navigieren gesetzt. Die Fehlerbehandlung verwendet `useEffectEvent`. Bei der Browserautomatisierung ließ sich der Statusfilter über seinen sichtbaren Namen und die Rolle „combobox“ zuverlässig ansprechen. Nach dem Browserdurchlauf wurde für geöffnete Akten zusätzlich eine Zugriffsprüfung beim Fensterfokus und alle 30 Sekunden ergänzt. Sie wurde mitgebaut, der zeitgesteuerte Ablauf nicht separat im Browser geprüft.

**Testergebnisse.**

| Prüfung | Beobachtung |
| --- | --- |
| Backend | 23 von 23 Tests in 15,47 Sekunden bestanden. Sieben neue Tests umfassen beide Rollen, ungültige Eingaben, Suche, Archiv, Zählung, CSRF, fehlende Anmeldung, Fremdzugriff, Übergabe, Demo-Daten und Migration. |
| Migration | Archivierte Altakte 42 erhielt K-000042. Nach zweimaligem Start blieben Berater, Gespräch und Aufgabe verknüpft. Fremdschlüsselprüfung ohne Fehler. |
| Frontend | Sechs von sechs Tests bestanden. Neue Prüfungen für Formularrechte, Tabelle und Dashboard. Lint ohne Hinweise, Vite-Build erfolgreich. |
| Isolierter Docker-Test | Separates Projekt `finansea-test006-781c` auf Port 50975. Der explizite Demo-Befehl legte zuerst vier, anschließend null weitere Kunden an. |
| Browser | Arturs Testkonto legte Nora Fiktiv an, änderte den Wohnort, archivierte die Akte und fand sie über Nummer und Archivfilter wieder. Nach Reaktivierung waren drei eigene Kunden aktiv. Der Admin sah fünf und übertrug die Akte an Marius. Danach hatte Arturs Konto zwei aktive Kunden und keinen Treffer für Nora. Marius’ Konto zeigte drei und öffnete die Akte. Der Wechsel wurde zusätzlich in SQLite bestätigt. |
| Reguläres Docker-Projekt | Beide Container auf der regulären Installation gesund. Startseite HTTP 200, anonyme Kundenliste HTTP 401. Vorher und nachher gleiche Anzahlen von Benutzern, Kunden, Beratungen und Aufgaben. Sieben Tabellen und keine gemeldeten Fremdschlüsselfehler. Keine automatische Demo-Anlage. |

Die temporären Passwörter im isolierten Projekt wurden durch Zufallswerte ersetzt. Die Testcontainer wurden heruntergefahren, das Testvolume blieb erhalten. Ein Test auf einem separaten Mobilgerät wurde nicht durchgeführt.

**Dateien.** Neu sind `backend/customers.py`, `backend/tests/test_customers.py` und `frontend/src/Customers.jsx`. Geändert wurden `backend/app.py`, `backend/auth.py`, `backend/tests/test_auth.py`, `backend/tests/test_database.py`, `backend/Dockerfile`, `backend/.dockerignore`, `frontend/nginx.conf`, `frontend/src/App.jsx`, `frontend/src/index.css`, `frontend/tests/auth.test.js`, `README.md`, `PROJECT.md`, `ROADMAP.md`, `CHANGELOG.md`, `ENTWICKLUNGSBERICHT.md` und dieses Tagebuch.

**Beiträge und KI-Einsatz.** Der Auftraggeber legte die fachlichen Zugriffsrechte fest. Codex entwickelte Datenmodell, Migration, API, React-Ansichten, Tests und Dokumentation und führte den technischen Browser-Test aus. Arturs persönliche Abnahme betrifft 005. Die Nutzung der Demo-Konten ist keine persönliche Abnahme durch Artur oder Marius für 006.

**Ausarbeitung und Präsentation.** Am Beispiel einer Übergabe lassen sich relationale Fremdschlüssel, Rollen, objektbezogene Rechte und die dynamische Zählung gemeinsam zeigen. Dazu vor und nach dem Wechsel dieselbe Kundennummer suchen und die drei Dashboard-Zahlen vergleichen.

**Offen.** Beide persönlichen Abnahmen für 006 gemäß README, Marius’ Abnahme von 005, separate Freigabe für Commit und Push von 006 und Regeln für den späteren Zugriff auf historische Beratungsnotizen.

## 14.12.2026 – Auftrag 006.1 · Lokaler Demo-Schnelllogin

**Ausgangslage und Auftrag.** Der Rollenvergleich für die Kundenverwaltung erforderte wiederholte Passworteingaben. Gewünscht war ein Klick pro Demo-Konto bei unveränderter regulärer Anmeldung. Die Remote-Abfrage bestätigte `022361c`. Der lokal noch nicht veröffentlichte Stand aus 006 blieb erhalten.

**Ergebnis und Entscheidung.** Eine eigenständige Compose-Datei aktiviert den Demo-Modus, ein eigenes Buildziel und ein getrenntes Datenvolume. Nur das Demo-Frontend holt die drei zulässigen Optionen ab. Die Demo kennzeichnet sich auch nach der Anmeldung. Ein eigener Cookie-Name trennt die Sitzungen der beiden gleichzeitig geöffneten lokalen Anwendungen. Das reguläre Backend-Image enthält kein Schnelllogin-Modul.

**Ausschnitt aus docker-compose.demo.yml** für den Vortrag

```yaml
    ports:
      - "127.0.0.1:8081:80"
```

**Ausschnitt aus backend/local_demo.py** zur Auswahl der Identität

```python
alias = g.data.get("alias")
if set(g.data) != {"alias"} or not isinstance(alias, str) or alias not in ACCOUNTS:
    return jsonify(error="Ungültige Demo-Auswahl."), 400
```

Das Backend ermittelt die fest gebundene Nutzer-ID selbst und vergleicht Adresse, Rolle und Aktivstatus. Erst danach ruft es `start_session(user)` auf. Die gemeinsame Sitzungsfunktion erhält den bestehenden CSRF- und Berechtigungsablauf. Nur fehlende Konten werden initialisiert. Die gespeicherten Passwörter und Profile vorhandener Konten bleiben unverändert.

**Probleme und Lösungen.** Beim ersten Test der regulären Umgebung wurde die Sitzungstabelle vor der Initialisierung abgefragt. Durch Vorziehen von `init-db` im Test wurde der tatsächliche Startablauf nachgebildet. Zwei gleichzeitig laufende Vite-Testserver meldeten eine Portkollision. Der erste Server wird nun vor dem zweiten geschlossen. Der erste Docker-Versuch mit direkt eingebundener Projektdatei blieb beim Start hängen. Er wurde beendet und durch ein eigenes Docker-Buildziel ersetzt. Die genaue Ursache des Hängers wurde nicht festgestellt.

**Durchgeführte Prüfungen.**

| Prüfung | Beobachtung |
| --- | --- |
| Backend | Zuerst 11 von 12 neuen Tests bestanden. Nach Korrektur 12 von 12 und insgesamt 35 von 35 in 16,15 Sekunden. Auch zusätzliche IDs, falsche Aliase, gesperrte Konten, Adressübernahme, falsche Rolle, Host, Origin und fehlendes CSRF wurden geprüft. |
| Frontend | Acht von acht Tests bestanden, darunter reguläres Formular ohne Schnellwahl und Demo-Ansicht mit und ohne Backend-Liste. Lint, Build und pip-Prüfung erfolgreich. |
| Trennung | Zwei unterschiedliche Volume-Namen und vier gesunde Container. Regulärer POST auf Schnelllogin HTTP 404. Demo ohne CSRF HTTP 403. Der Demo-Code fehlte im regulären Backend-Image und der Aufruf im ausgelieferten regulären JavaScript. |
| Fehlkonfiguration | Import der Flask-App im regulären Container mit `DEMO_MODE=true` sowie im Demo-Container mit simuliertem `WEBSITE_SITE_NAME` brach erwartungsgemäß ab. Keine echte Azure-Umgebung verwendet. |
| Browser | Auf Port 8080 ausschließlich Passwortformular. Auf Port 8081 alle drei Schaltflächen verwendet und jeweils wieder abgemeldet. Vier explizit angelegte Demo-Akten beim Admin, zwei für Artur und zwei für Marius, mit unterschiedlichen Kundennummern. Nur beim Admin war die Benutzerverwaltung sichtbar. |

**Dateien.** Neu sind `docker-compose.demo.yml`, `backend/local_demo.py` und `backend/tests/test_demo.py`. Angepasst wurden `docker-compose.yml`, `backend/.dockerignore`, `backend/Dockerfile`, `backend/app.py`, `backend/auth.py`, `frontend/Dockerfile`, `frontend/src/App.jsx`, `frontend/src/index.css`, `frontend/tests/auth.test.js`, `AGENTS.md`, `README.md`, `PROJECT.md`, `ROADMAP.md`, `CHANGELOG.md`, `ENTWICKLUNGSBERICHT.md` und dieses Tagebuch.

**Beiträge und KI-Einsatz.** Der Auftraggeber definierte die drei Konten, die Isolation und die Sicherheitsanforderungen. Codex implementierte den lokalen Modus, führte die automatisierten Tests und den Browservergleich durch und dokumentierte die Ergebnisse. Für 006.1 liegen noch keine persönlichen Prüfergebnisse von Artur oder Marius vor.

**Relevanz und nächste Schritte.** Für die Präsentation zuerst 8080 und 8081 nebeneinander zeigen. Dann anhand der Kundenlisten erläutern, wie sich vereinfachter Identitätsnachweis und unveränderte Zugriffsprüfung unterscheiden. Persönliche Abnahmen nachtragen und 006 sowie 006.1 erst nach gesonderter Freigabe veröffentlichen. Die lokale Demo nach Gebrauch beenden und von Azure fernhalten.

## 14.12.2026 – Tagesabschluss für 006 und 006.1

**Auftrag und Ausgangslage.** Artur gab im Tagesabschlussauftrag Commit und Push des getesteten Zwischenstands frei. Lokal lagen 19 geänderte und sechs neue Dateien auf Basis von `022361c` vor. Die erste GitHub-Abfrage scheiterte an der DNS-Auflösung. Die Wiederholung mit Netzwerkzugriff bestätigte denselben Stand auf dem einzigen Remote-Branch `main`.

**Ergebnis und Entscheidung.** Der Schnelllogin 006.1 ist bereits umgesetzt. In `backend/local_demo.py` führt `return start_session(user)` nach der Kontoprüfung zur regulären Sitzungsverwaltung. Die Bindung `127.0.0.1:8081:80` in `docker-compose.demo.yml` trennt den lokalen Zugang vom regulären Port 8080. Die gemeinsame Sicherung umfasst beide Aufträge. Zum Abschluss wurden ausschließlich PROJEKTTAGEBUCH.md, ENTWICKLUNGSBERICHT.md, ROADMAP.md und CHANGELOG.md ergänzt. Die Funktionsdateien sind in den beiden vorherigen Einträgen aufgeführt.

**Prüfungen.** 35 von 35 Backend-Tests mit pytest in 16,64 Sekunden und acht von acht Frontend-Tests bestanden. Oxlint, Vite-Build mit Erhalt vorhandener Ausgaben und beide Compose-Konfigurationsprüfungen erfolgreich. Kein erneuter Browserlauf. Die früheren Browserprüfungen sind im Eintrag zu 006.1 dokumentiert.

**Beiträge und Präsentation.** Quelle ist Arturs heutiger Auftrag. Codex prüfte Git, Implementierung und Tests und aktualisierte die Übergabe. Für Marius ist zum Tagesabschluss kein neuer Beitrag belegt. Für die Ausarbeitung lassen sich die automatisierte Prüfung der Zugriffsrechte, die Versionssicherung und die persönliche Abnahme als getrennte Schritte erläutern.

**Wiedereinstieg.** Die persönliche Abnahme von Auftrag 006 durch Artur und Marius steht ausdrücklich aus. Zuerst mit den drei Demo-Konten Anlage, Bearbeitung, Archivierung, Reaktivierung und Beraterwechsel einschließlich Kundenzähler prüfen. Ergebnisse pro Person festhalten. Auch 006.1 und Marius’ Abnahme von 005 sind offen. Danach die Leserechte für frühere Gespräche klären.

## 15.12.2026 – Nachtrag zum Tagesabschluss vom 14.12. · Abnahme von 006 und 006.1

**Ausgangslage und Auftrag.** Der [Commit 50fe95a](https://github.com/Artur-Finansea/Finansea-Beraterwelt-Uni/commit/50fe95a) enthält beide Funktionen. Artur beauftragte die Dokumentation der persönlichen Abnahme, eine erneute Prüfung der Demo-Trennung und die Veröffentlichung. Nach anfänglichen DNS- und Docker-Zugriffsfehlern bestätigten die freigegebenen Abfragen den gleichen Stand auf main und GitHub sowie eine laufende Demo. Der reguläre Betrieb war gestoppt.

**Persönlicher Nachweis aus Arturs Nachricht vom 15.12.2026.** Artur hat 006 mit 10 von 10 manuellen Prüfungen zu Kundenverwaltung, Rollenberechtigungen und Beraterwechsel sowie 006.1 mit 5 von 5 Prüfungen der Demo-Schnelllogins abgenommen. Er bestätigte außerdem 35 bestandene Backend- und 8 Frontend-Tests. Für Marius liegt keine neue Abnahme vor.

**Unabhängige Nachprüfung durch Codex.** 35/35 Backend-Tests in 16,72 Sekunden, 8/8 Frontend-Tests, Oxlint, Vite-Build und beide Compose-Konfigurationsprüfungen erfolgreich. Codex prüfte das reguläre Backend-Image ohne Netzwerk und ohne reguläres Datenvolume, um die gestoppte Instanz unverändert zu lassen. Das Modul `local_demo` fehlte. GET auf `/api/auth/demo` und POST auf `/api/auth/demo-login` ergaben jeweils HTTP 404. Die laufende Demo bot die drei vorgesehenen Konten an und antwortete ohne CSRF-Token mit HTTP 403. Beide Container verwenden getrennte Datenvolumes. Die Demo war an die lokale Adresse gebunden.

**Technische Einordnung.** In `backend/Dockerfile` schließt das Standardziel `FROM base AS regular` das Demo-Modul aus. Die Konfigurationsprüfung in `backend/app.py` verhinderte beim Test den regulären Start mit `DEMO_MODE=true` und den Demo-Start mit simuliertem Azure-Merkmal. Kein neuer Browserlauf und keine echte Azure-Bereitstellung.

**Ergebnis und Ausblick.** Codex ergänzte ausschließlich PROJEKTTAGEBUCH.md, ENTWICKLUNGSBERICHT.md, ROADMAP.md und CHANGELOG.md. Für die Präsentation zeigen die beiden HTTP-Ergebnisse den Unterschied zwischen einer fehlenden Route und einer verweigerten Anfrage. Marius’ persönliche Abnahme von 005, 006 und 006.1 nachtragen, sobald sie vorliegt. Vor der Beratungshistorie die Leserechte nach einem Beraterwechsel klären.

## 15.12.2026 – Auftrag 007 · Vom Foliensatz zum digitalen Erstgespräch

**Ausgangssituation und Ziel.** Laut Auftrag und nachgereichtem Text sollte das bisherige Erstgespräch aus einer Präsentation in eine gemeinsame Arbeitsoberfläche überführt werden. Der Ausgangsstand `adba6cf` auf main stimmte nach Wiederholung der zunächst blockierten GitHub-Abfrage mit dem Remote-Stand überein. Das Modell Consultation und die Kundenrechte waren vorhanden. Strukturierte Gesprächseingaben, Rechner und eine geschützte Präsentationsauswahl fehlten.

**Analyse und Prozess.** Codex wertete 29 Folien und die zugeordneten Notizen der bereitgestellten Datei „Finansea - Präsentation Erstgespräch.pptx“ aus. Die Hinweise für das Gespräch wurden von den sichtbaren Fragen getrennt. Aus den Folien 1–9 entstanden Einstieg, Alltag und Ziele, aus 10–21 Haushalt, Vermögen, Ausfallszenarien, Ruhestand und Kaufkraft, aus 22–29 Finanzhaus und Abschluss. Der [Entwicklungsbericht](ENTWICKLUNGSBERICHT.md) belegt Rechengrößen, Quellenzeiträume und Abweichungen zur Vorlage. Echte Kontaktdaten, Fotos und die Originaldatei wurden nicht übernommen.

**Arbeitsergebnis und Entscheidungen.** Zehn frei wählbare Abschnitte verbinden die Akte mit Gesprächsführung, Speicherung, Pause und Abschluss. Die Erwartungen werden wörtlich wiederverwendet. Eine Immobilie ist ein Vermögenswert, die Restschuld gehört in die Bilanz und die Rate in den Haushalt. Die 79-Prozent-Ersatzquote und 2,5 Prozent Inflation sind veränderbare Szenarien. Das Rentenmodell verwendet geprüfte Werte für das zweite Halbjahr 2026. Nettoziel, Bruttorente und nominaler Zukunftsbedarf sind getrennt. Die vollständige Vertragsprüfung bleibt ein Folgeschritt.

**Technik und Datenschutz.** Die relationale Erweiterung first_meetings bewahrt alte Beratungen. React aktualisiert Diagramme direkt. Flask prüft und berechnet die Ergebnisse beim Speichern selbst. Ein Versionsvergleich verhindert das stille Überschreiben paralleler Änderungen. Nach der Übergabe verliert der bisherige Berater den Aktenzugang. Der Nachfolger erhält nur freigegebene Abschlussfelder. Interne Notizen, fremde Entwürfe und abgebrochene Gespräche bleiben verborgen. Admins dürfen Entwürfe bearbeiten. Die Kundenansicht wird separat aus erlaubten Feldern aufgebaut. Die Freigabe gilt zugleich für spätere Nachfolger.

Auszüge aus `backend/meetings.py` zur Begrenzung der Punkte und zur Auswahl freigegebener Daten in zwei verschiedenen Funktionen.

```python
points = min(n["gross"] * n["salaries"], MODEL["ceiling"]) / MODEL["average"]
fields = (keys & SHARED) | (NUMBERS if "numbers" in keys else set())
```

**Dateien.** Neu sind `backend/meetings.py`, `backend/tests/test_meetings.py`, `frontend/src/Meeting.jsx`, `frontend/src/Guide.jsx`, `frontend/src/Finance.jsx`, `frontend/src/guideData.js`, `frontend/src/finance.js`, `frontend/src/meeting.css`, `frontend/tests/meeting.test.js` und `ABNAHME-007.md`. Geändert wurden `backend/app.py`, `backend/auth.py`, `backend/Dockerfile`, `backend/.dockerignore`, `backend/tests/test_auth.py`, `backend/tests/test_database.py`, `frontend/src/App.jsx`, `frontend/src/Customers.jsx`, AGENTS.md, PROJECT.md, README.md, ROADMAP.md, CHANGELOG.md, ENTWICKLUNGSBERICHT.md und dieses Tagebuch.

**Prüfungen und Probleme.** 39/39 Backend-Tests einschließlich zweimaliger Initialisierung mit alter Beratung bestanden. Der erste Frontend-Lauf bestand mit 12 Tests und meldete eine Vite-Portkollision. Nach Abschalten des zusätzlichen Test-WebSockets und einem weiteren Diagrammtest bestanden 13/13. Warnungen zu React-Exports, Hooks und Ref-Zugriff wurden durch Trennung der Module und Zustände beseitigt. Lint, Build und beide Compose-Konfigurationen erfolgreich. Die Demo wurde gebaut und auf Port 8081 gestartet.

Im Browser war nach dem Neubau zuerst ein Neuladen nötig. Mit dem Demo-Konto Artur und Lina Beispiel wurden alle zehn Abschnitte geöffnet. Kontrollwerte waren 1.000 € Überschuss, 630 € Einkommenslücke, 1.768,12 € Bruttorente, 731,88 € Mindestlücke und 5.933,01 € künftiger Monatsbedarf. Nach Pause und Fortsetzung blieben Daten erhalten. Finanzhaus, Termine und Freigabe wurden geprüft. Die interne Testnotiz und eine nicht freigegebene Vereinbarung erschienen nicht in der Präsentation. Nach Bestätigung blieb der Abschluss schreibgeschützt. Das Testgespräch bleibt im Demo-Volume. Der eingebettete Browser blockierte natives Vollbild. Die ergänzte Fensteransicht funktionierte nach erneutem Build. Kein neuer regulärer Containerstart und kein Azure-Test.

**Beiträge und KI-Einsatz.** Artur stellte die fachliche Vorlage und die Anforderungen einschließlich der vorläufigen Übergaberegel im Auftragsverlauf bereit. Codex analysierte den Foliensatz, prüfte Originalquellen, implementierte und testete die Anwendung und erstellte Dokumentation sowie Abnahmebogen. Das Demo-Konto Artur wurde im Browser von Codex bedient. Eine persönliche Abnahme von 007 durch Artur oder Marius liegt nicht vor. Ein eigener Umsetzungsbeitrag von Marius zu 007 ist bislang nicht belegt.

**Wissenschaftliche Relevanz und nächste Schritte.** Für die Ausarbeitung lässt sich an der einmaligen Erfassung der Erwartungen die Wiederverwendung von Gesprächsdaten zeigen. Der Vergleich der beiden Ansichten veranschaulicht die Trennung von Präsentation und serverseitiger Berechtigung. Mit dem [Abnahmebogen](ABNAHME-007.md) beide persönlichen Prüfungen und natives Vollbild nachholen. Später einen synchronisierten zweiten Bildschirm, Folgeberatung, Historie und Aufgaben planen. Keine Commit- oder Push-Freigabe für 007.

## 15.12.2026 – Nachtrag zu 007 · Persönliche Abnahme durch Artur und Freigabe

**Auftrag und Ausgangslage.** Die Umsetzung von 007 lag auf Basis von `adba6cf` im Arbeitsverzeichnis. Artur bestätigte die persönliche Abnahme und erteilte die Freigabe für Commit und Push unter der Bedingung eines unveränderten Remote-Stands und erfolgreicher Tests. Die erste GitHub-Abfrage scheiterte an der DNS-Auflösung. Die Wiederholung mit Netzwerkzugriff bestätigte denselben Stand auf main.

**Nachweis.** Laut Arturs Abnahmemeldung vom 15.12.2026 bestanden alle 15 manuellen Prüfungen. Je fünf betrafen Gesprächsführung, Inhalte und Berechnungen sowie Präsentation und Abschluss. Artur prüfte insbesondere die Kundenansicht ohne interne Notizen, das native Vollbild in seinem normalen Browser und den erneuten Aufruf abgeschlossener Gespräche. Er nannte keine Verbesserungswünsche. Marius’ persönliche Abnahme bleibt offen.

**Dokumentationsentscheidung.** Der ursprüngliche Testplan und die gemeldeten Einzelprüfungen sind unterschiedlich gegliedert. Das [Abnahmeprotokoll](ABNAHME-007.md) führt die tatsächlich bestätigten Punkte separat von ergänzenden Testfällen. Die frühere Vollbildbeschränkung betraf den eingebetteten Browser. Der bestehende Aufruf `await document.documentElement.requestFullscreen()` in `frontend/src/Meeting.jsx` musste für die Abnahme nicht geändert werden.

**Erneute Prüfungen.** 39/39 Backend-Tests mit isolierten Datenbanken in 17,99 Sekunden und 13/13 Frontend-Tests bestanden. Oxlint, Vite-Build mit Erhalt bestehender Ausgaben und die Konfigurationsprüfung beider Compose-Dateien erfolgreich. Kein erneuter Browserlauf durch Codex, kein neuer Containerstart und kein Azure-Test in diesem Nachtrag.

**Beiträge und Dateien.** Artur führte die persönliche Prüfung durch. Codex wiederholte die automatisierten Tests, prüfte die Git-Ausgangslage und aktualisierte ABNAHME-007.md, PROJECT.md, README.md, ROADMAP.md, CHANGELOG.md, ENTWICKLUNGSBERICHT.md und PROJEKTTAGEBUCH.md. Keine funktionalen Änderungen. Die Implementierungsdateien stehen im vorherigen Eintrag.

**Ausarbeitung und nächste Schritte.** Die beiden Browserumgebungen zeigen, weshalb automatisierte Prüfungen und die persönliche Abnahme im Zielbrowser getrennt dokumentiert werden. Marius’ Prüfergebnisse für 005, 006, 006.1 und 007 nach seiner Rückmeldung ergänzen. Anschließend Folgeberatung und Historie einschließlich Zugriffsregeln planen.

## 15.12.2026 – Auftrag 008 · Kundenberatung und Beratungshistorie

**Aufgabenstellung und Ausgangslage.** Artur beauftragte sechs weitere Gesprächsarten sowie einen gemeinsamen Verlauf innerhalb der Akte und im Hauptmenü. Die bestehende Akte führte bereits Erstgespräche mit Freigaben. Der Arbeitsstand war sauber. Nach zunächst fehlender DNS-Auflösung bestätigte der erneute GitHub-Abgleich `e7777ea` als lokalen und veröffentlichten Stand auf main.

**Ergebnis.** Bestandsaufnahme, Bedarfsanalyse, Ergebnisgespräch, Vertragsberatung, Jahresgespräch und Sonstiges Kundengespräch verwenden ein gemeinsames Formular. Gesprächsdatum, Autor, Anlass, Bedürfnisse, Sparten, Handlungsbedarf, Empfehlungen und Gründe, Entscheidungen, Fragen, Vereinbarungen, Folgetermin und interne Notizen sind nachvollziehbar. Aus der letzten freigegebenen Erstberatung gelangen ausgewählte Angaben in die neue Beratung. Die Originaldaten bleiben bestehen. Die Historie zeigt alle sichtbaren Gespräche nach Termin, grenzt sie über Suche und Filter ein und erlaubt die Fortsetzung offener Einträge. Das Dashboard zählt die sichtbaren Gespräche.

**Entscheidungen und Begründung.** Die Datenbank beschränkt den Grundtyp auf Erstgespräch und Beratung. Eine zusätzliche 1:1-Tabelle `advice` trägt die sechs Unterarten und verweist optional auf die Erstgesprächsquelle. So bleibt das bisherige Schema gültig. `consultation_addenda` ergänzt Abschlüsse durch neue Datensätze mit eigenem Autor, Zeitpunkt und Freigabe. Die Revision verhindert das unbemerkte Überschreiben paralleler Entwurfsänderungen. Die Speicherung in Folgeberatungen erfolgt ausdrücklich per Schaltfläche. Historische Datensätze ohne Erweiterung bleiben lesbar.

Auszüge aus `backend/history.py`. Die erste Zeile begrenzt die Abfrage im Beraterzweig. Die zweite verwendet die gemeinsame Feldauswahl aus 007 bei der Anlage.

```python
stmt = stmt.where(Customer.advisor_id == g.user.id)
answers = released_answers(first) if first else {}
```

**Sicherheit und Prozess.** Bei Wechsel verliert der Vorgänger seinen normalen Aktenzugriff. Erstgespräche behalten ihre Feldfreigaben. Bei den neuen Beratungen ist die Weitergabe von Anlass und Fachfeldern standardmäßig deaktiviert. Interne Notizen sind davon ausgeschlossen. Ein Nachtrag hat eine eigene Sichtbarkeit und erfordert weiterhin Zugriff auf den Abschluss. Die Regeln gelten serverseitig auch für direkte API-Aufrufe.

**Probleme und Lösungen.** Eine Lint-Warnung zur Erzeugung des heutigen Datums im Renderdurchlauf wurde durch einmalige Initialisierung gelöst. Beim Browserlauf führte „Zur Akte“ aus einem über die globale Historie geöffneten Erstgespräch zum Verlauf. Die Navigation wurde korrigiert und nach erneutem Demo-Build mit der betroffenen Akte geprüft.

**Tests.** Abschließend 43/43 Backend-Tests in 21,70 Sekunden und 18/18 Frontend-Tests bestanden. Lint, Build mit Erhalt bestehender Ausgaben und beide Compose-Konfigurationen erfolgreich. Die additive Migration bewahrte ein bestehendes Erstgespräch und einen alten Beratungseintrag bei zweimaligem Start der Initialisierung. In der isolierten Demo auf Port 8081 wurden für Lina Beispiel die Übernahme aus 007, Planung, Eingabe, Entwurf, Fortsetzen, Abschluss, Schreibschutz, interner Nachtrag, Filter und Wiederaufruf geprüft. Das Konto Marius sah den fremden Testeintrag nicht. Bei 390 Pixeln Breite funktionierten Auswahl und Rückweg ohne horizontalen Überlauf. Beraterwechsel und Abbruch wurden im Backend getestet. Kein neuer regulärer Containerstart, kein Azure-Test und keine persönliche Abnahme.

**Dateien.** Neu sind `backend/history.py`, `backend/tests/test_history.py`, `frontend/src/History.jsx`, `frontend/src/history.css`, `frontend/tests/history.test.js` und `ABNAHME-008.md`. Geändert wurden `backend/.dockerignore`, `backend/Dockerfile`, `backend/app.py`, `backend/auth.py`, `backend/meetings.py`, die Backend-Tests test_auth.py, test_database.py und test_meetings.py, die React-Dateien App.jsx, Customers.jsx, Guide.jsx, der Frontend-Test auth.test.js sowie AGENTS.md, PROJECT.md, README.md, ROADMAP.md, CHANGELOG.md, ENTWICKLUNGSBERICHT.md und dieses Tagebuch.

**Beiträge und KI-Einsatz.** Quelle ist Arturs Auftrag 008. Er bestätigte den Versicherungsspiegel 008.1, den Altersvorsorgevergleich nach funktionalem Vorbild von Honorarkonzept 008.2 und die PDF-Beratungsdokumentation 008.3. Codex analysierte den Bestand, entwickelte die Erweiterung, führte Tests einschließlich Demo-Browserlauf durch und schrieb die Dokumentation. Die Demo-Rollen Artur und Marius wurden von Codex bedient. Für Marius ist in diesem Auftrag kein eigener Umsetzungsbeitrag belegt.

**Ausarbeitung und offene Aufgaben.** Am Beispiel der Übernahme von Zielen lässt sich zeigen, wie Daten wiederverwendet werden und der ursprüngliche Gesprächsstand erhalten bleibt. Ein Nachtrag demonstriert die Trennung von Abschluss und späterer Ergänzung. Eine messbare Zeitersparnis wurde nicht untersucht. Artur und Marius prüfen mit [ABNAHME-008.md](ABNAHME-008.md). Die drei Werkzeuge, Aufgaben und Azure bleiben separate Schritte. Kein Commit und kein Push.

## 16.12.2026 – Nachtrag zu 008 vom 15.12. · Persönliche Abnahme und Veröffentlichungsfreigabe

**Auftrag und Ausgangslage.** Die Kundenberatung und Historie lagen lokal auf Basis von `e7777ea` vor. Artur gab Commit und Push unter der Bedingung erfolgreicher Tests und eines unveränderten Remote-Stands frei. Die erste GitHub-Abfrage scheiterte an der DNS-Auflösung. Die Wiederholung mit Netzwerkzugriff bestätigte denselben Stand auf main.

**Arturs Beitrag und Quelle.** Laut seiner Abnahmemeldung vom 16.12.2026 bestätigte Artur 6/6 Prüfungen zur Kundenberatung, 5/5 zur Beratungshistorie und 5/5 zu Sicherheit und Integration. Alle 16 Prüfungen bestanden, keine Verbesserungswünsche. Die früheren Ergebnisse zu 005, 006, 006.1 und 007 ergeben mit 008 insgesamt 7 + 10 + 5 + 15 + 16 = 53 bestandene manuelle Prüfungen. Marius’ persönliche Abnahmen stehen weiterhin aus.

**Entscheidung zum Nachweis.** Das Abnahmeprotokoll trennt die gemeldeten Bereichsergebnisse vom detaillierten Prüfplan. Artur hat die Versionskonfliktbehandlung nicht ausdrücklich persönlich abgenommen. In `backend/tests/test_history.py` prüft `assert save(a,row).status_code == 409` einen erneuten Schreibversuch mit veralteter Revision. Der technische Nachweis zählt nicht zusätzlich als manuelle Prüfung.

**Tests und Probleme.** Codex wiederholte die Tests. 43/43 Backend-Tests mit isolierten Datenbanken bestanden in 22,80 Sekunden. Auch 18/18 Frontend-Tests bestanden. Beim ersten Lauf meldete Vite einen Zugriffsfehler beim Aufräumen eines temporären Cache-Verzeichnisses. Der erneute Lauf mit erweitertem Zugriff bestand ohne Meldung. Oxlint, Vite-Build mit Erhalt bestehender Ausgaben und beide Compose-Konfigurationsprüfungen erfolgreich. Keine erneute Browserprüfung, kein neuer Containerstart und kein Azure-Test.

**Dateien und KI-Einsatz.** Codex dokumentierte die Abnahme und bereitete die Veröffentlichung vor. In diesem Schritt wurden ABNAHME-008.md, README.md, PROJECT.md, ROADMAP.md, CHANGELOG.md, ENTWICKLUNGSBERICHT.md und PROJEKTTAGEBUCH.md aktualisiert. Der Funktionsstand aus dem vorherigen Eintrag blieb unverändert.

**Ausarbeitung und offene Aufgaben.** Der Unterschied zwischen automatisiertem Konflikttest und persönlicher Abnahme eignet sich für den Abschnitt zur Qualitätssicherung. Marius’ Ergebnisse nach seiner Rückmeldung ergänzen. Für 008.1 Vertragsfelder und Rechte abstimmen. 008.2 und 008.3 bleiben eigene Aufträge.

## 16.12.2026 – Nach 008 die parallele Entwicklung vorbereiten

**Ausgangslage und Ziel.** Laut Arturs Organisationsauftrag hat Marius die Übergabe und die Einstiegsprompts erhalten. Artur legte die Arbeitsteilung fest. Der saubere lokale Stand entsprach dem einzigen veröffentlichten Branch `main` bei `d10cb4d65ee58015210a93f3441bd06f31289075`. Ziel ist die gleichzeitige Arbeit an 008.1 und 009 bei stabilem Hauptbranch.

**Ergebnis und Entscheidungen.** Artur übernimmt 008.1 bis 008.3, Marius 009 und 010. Design, Sicherheit, Gesamttests und Azure bleiben gemeinsam. Eigene Feature-Branches, gegenseitig geprüfte Pull Requests und getrennte Berichte machen Beiträge nachvollziehbar. Artur genehmigte die direkte Veröffentlichung der Organisationsänderungen als Ausnahme. Für Marius liegt in diesem Schritt kein eigener Arbeitsnachweis vor.

**Technisches Beispiel und Probleme.** In `backend/app.py` steht `__tablename__ = "tasks"` bereits fest. 009 kann das Modell nutzen. Eine bestehende Zuweisung löst die Frage der Sichtbarkeit nach Beraterwechsel nicht. Vor 010 müssen Aufgabenliste und Kennzahl dieselben Rechte berücksichtigen. Der erneute Zugriff auf GitHub scheiterte in der eingeschränkten Umgebung an der Namensauflösung. Mit Netzwerkzugriff bestätigte `git ls-remote --heads origin` den unveränderten Stand.

**Dateien und KI.** Codex prüfte Git, Code und Tests, erstellte [Zusammenarbeit](ZUSAMMENARBEIT.md), [Berichtsvorlage](berichte/VORLAGE.md) und [Organisationsbericht](berichte/Organisation/Artur.md) und ergänzte AGENTS.md, ROADMAP.md, CHANGELOG.md, ENTWICKLUNGSBERICHT.md sowie PROJEKTTAGEBUCH.md. Keine Anwendungs- oder Datenbankänderungen.

**Aktuelle Prüfungen.** 43/43 Backend-Tests in 22,00 Sekunden und 18/18 Frontend-Tests bestanden. Lint und Build erfolgreich. Keine neue persönliche Abnahme, kein Docker-, Browser- oder Azure-Test.

**Ausarbeitung und nächste Schritte.** Am Beispiel einer Aufgabe nach Beraterwechsel lässt sich erklären, warum getrennt entwickelte Module dieselben Zugriffsregeln benötigen. Vertragsfelder, Aufgabenrechte und Migrationsreihenfolge abstimmen. Marius’ Abnahmen für 005, 006, 006.1, 007 und 008 bleiben offen.

## 16.12.2026 – 008.1 · Versicherungsspiegel und interaktiver Versicherungsoptimierer

**Auftrag und Ausgangslage.** Artur konkretisierte im eingefügten Auftrag 008.1 den bisherigen Platzhalter in der Akte. Ausgehend von `02d28be` sollen Bestand, fachliche Bewertung, vorgeschlagene Änderungen und tatsächliche Umsetzung im Ergebnisgespräch unterscheidbar sein. Ausschließlich auf `feature/versicherungsspiegel` gearbeitet.

**Ergebnis und Entscheidungen.** Die Kundenakte und die Folgeberatung verwenden dieselbe Komponente. Fünf zusätzliche Tabellen verbinden Verträge, Leistungen, Konzepte, Versionen und Maßnahmen. Jede Speicherung bewahrt eine neue Vergleichsversion. Vertragsrevisionen und Konzeptrevisionen verhindern stilles Überschreiben. Der Kunde sieht ausgewählte Angaben in der Vollbildansicht und zwei PDFs. Private Notizen sind autorbezogen. Nur freigegebene Schlussstände werden für Nachfolger sichtbar.

**Rechenbeispiel und Code.** `backend/insurance_math.py` verwendet `change = None if None in (old, new) else new - old`. So bleibt eine unbekannte Differenz offen. Bei den fiktiven Beispielen stehen 72 € jährlicher Ersparnis 24 € Mehrkosten für besseren Fahrradschutz gegenüber. Die Differenz von 48 € bleibt von 25 € Einmalkosten getrennt. Das eignet sich für die Präsentation von Preis und Leistungsqualität.

**Probleme und Lösungen.** Für große Konzepte das Anfragelimit nur im Versicherungsmodul auf 1 MiB gesetzt. Eine Lint-Warnung durch einen unnötigen Export behoben. Bei der ersten Sichtprüfung war eine Leistungstabelle auf der Folgeseite vom Vertrag getrennt. Vertragsblöcke gruppiert und erneut gerendert. Poppler meldete fehlende Anzeigeschriften, die geprüften deutschen Beispieltexte und Eurozeichen waren lesbar.

**Prüfungen.** 50/50 Backend-Tests mit isolierten Datenbanken in 25,72 Sekunden, 22/22 Frontend-Tests, Lint, Build und beide Compose-Konfigurationen erfolgreich. Zwei erfolgreiche Edge-Durchläufe gegen die Docker-Demo mit jeweils neuer fiktiver Akte. PDF-Text und gerenderte Seiten, Vollbild, Spartenfilter, Beitragsänderung und Zugriff aus dem Ergebnisgespräch geprüft. Kein neuer regulärer Containerstart, Azure-Test oder persönlicher Abnahmenachweis.

**Dateien.** Backend unter `backend/` mit `insurance.py`, `insurance_math.py`, `insurance_pdf.py`, `app.py`, `auth.py`, `requirements.txt`, `Dockerfile`, `.dockerignore` und Tests `test_auth.py`, `test_database.py`, `test_insurance.py`. Frontend unter `frontend/src/` mit `Customers.jsx`, `History.jsx`, `Insurance.jsx`, `InsuranceForms.jsx`, `InsuranceView.jsx`, `insuranceData.js` und `insurance.css`. Unter `frontend/tests/` die Dateien `insurance.test.js` und `insurance_demo.py`. Dokumentation in README.md, PROJECT.md, ROADMAP.md, CHANGELOG.md, PROJEKTTAGEBUCH.md, [Abnahmeplan](ABNAHME-008.1.md), [Bericht](berichte/008.1/Artur.md) und [Abstimmungsvorlage](berichte/008.1/Abstimmung-009.md).

**Nachweise und nächste Schritte.** Artur stellte die fachlichen Anforderungen. Codex analysierte den Bestand, implementierte die Module, erstellte fiktive Beispiele, führte die Prüfungen durch und dokumentierte die Ergebnisse. Kein bestätigter Beitrag von Marius zu 008.1. Für die Ausarbeitung sind die unveränderlichen Vergleichsstände und die Trennung von Entscheidung und Umsetzung relevant. Abnahmen beider Personen, Rückmeldung zu 009, fachliche Bestätigung der Berechnungsannahmen und Freigabe zur Veröffentlichung stehen aus.

## 16.12.2026 – Nachtrag zu 008.1 · Persönliche Abnahme und Abschlussprüfung

**Quelle und Auftrag.** Artur bestätigte im Abschlussauftrag die vollständige persönliche Abnahme des Versicherungsspiegels ohne Verbesserungswünsche. Der zuvor offene Stand wird damit für Artur aktualisiert. Für Versicherungsbestand meldete er 5/5, Optimierung 7/7, Präsentation und PDF 4/4 sowie Sicherheit und Historisierung 2/2. Das ergibt 18/18, zusammen mit den 53 früheren Prüfungen 71.

**Abgleich und wissenschaftliche Bedeutung.** Die Rückmeldung enthält keine nummerierten Einzelergebnisse. Im [Prüfplan](ABNAHME-008.1.md) betreffen mehrere Schritte mehr als einen Bereich. Die thematische Zuordnung ist deshalb als Abgleich gekennzeichnet. Beispielsweise prüft `backend/tests/test_insurance.py` mit `assert write(a,path+"/2",dict(PLAN,revision=1),"PATCH").status_code == 409` einen überholten Stand. Das belegt den technischen Schutz und zählt nicht als eigene persönliche Bestätigung des Zwei-Fenster-Ablaufs. Für die Präsentation lassen sich so automatisierter Nachweis und fachliche Abnahme getrennt erklären.

**Aktuelle Wiederholung durch Codex.** 50/50 Backend-Tests mit isolierten Datenbanken in 27,03 Sekunden, 22/22 Frontend-Tests, Lint, Build und beide Compose-Konfigurationen erfolgreich. Der zusätzliche Edge-Test mit einer neuen fiktiven Akte in der laufenden Docker-Demo bestand einschließlich PDF-Download, Vollbild und Ergebnisgespräch. Kein neuer Containerstart, keine neue visuelle PDF-Prüfung, kein Azure-Test.

**Organisation, Dateien und KI-Einsatz.** Codex verglich Git- und Prüfstand, dokumentierte die Abnahme in ABNAHME-008.1.md, berichte/008.1/Artur.md, PROJECT.md, README.md, ROADMAP.md, CHANGELOG.md und PROJEKTTAGEBUCH.md und bereitete die Veröffentlichung vor. Keine neue Funktion beim Abschluss. Ausgangsstand von `main` und `feature/versicherungsspiegel` war `02d28be`. Kein weiterer veröffentlichter Entwicklungsbranch sichtbar. Freigabe ausschließlich für Commit und Push auf den Feature-Branch und einen Pull Request gegen `main` ohne Merge.

**Offen.** Marius’ persönliche Abnahmen und die tatsächliche Abstimmung zu 009 bleiben ausstehend. Vor Integration insbesondere Übergaberechte, doppelte Aufgaben, Kennzahlen, Modellregistrierung, Docker-Dateilisten und Kundennavigation gemeinsam prüfen.

## 19.12.2026 – Auftrag 008.2a · Rechenkern für den Altersvorsorgevergleich

**Ausgangslage und Freigabe.** Artur bestätigte die Modellentscheidungen und Zusatzfälle aus `Codex-Auftrag-008.2a.md`. Im Folgeauftrag erlaubte er die eigenständige Entwicklung ohne vorherige Integration von 008.1. Die gemeinsame Prüfung des Versicherungsspiegels bleibt erforderlich. GitHub zeigte `main` bei `02d28be` und `feature/versicherungsspiegel` bei `e679c50`. PR #1 blieb ein offener Entwurf. Keine weiteren veröffentlichten Entwicklungsbranches sichtbar.

**Trennung der Arbeitsstände.** Codex sicherte die sieben vorhandenen Dokumentationsdateien außerhalb des bisherigen Arbeitsordners. Der Vergleich von Originalen, Kopien und SHA-256-Manifest bestätigte 7/7 vor und nach der Arbeit. Im neuen Git-Worktree auf `feature/altersvorsorge-rechenkern` vom aktuellen `origin/main` wurden ausschließlich der Konzeptbericht und die Referenzfälle übernommen. Weder der Arbeitsstand von 008.1 noch Marius’ Aufgabenbereiche wurden bearbeitet. Kein Merge, Commit, Push, PR oder Deployment für 008.2a.

**Ergebnis und technische Entscheidungen.** Modell 008.2a-1 verwendet dezimale Zahlungspläne und getrennte Buchungen für Kapital, Kosten und externe Honorare. Die Vergleichsprüfung berücksichtigt die Fälligkeit, das Kundenbudget und die Renditeannahmen. Ein veränderter Eingabestand entwertet die vorherige Bestätigung. In `backend/retirement/metrics.py` fasst `flows[-1] += payout - settlement` die Auszahlung und Ablösung mit der letzten bereits erfassten Zahlung zusammen. Dies verhindert die doppelte Erfassung des letzten Monats.

**Probleme und Lösungen.** Ein erster Testprozess beendete sich nach 100 % nicht regulär. Die Wiederholung ohne pytest-Cache war erfolgreich. Ein Zusatztest erwartete fälschlich nur die Restschuld am letzten Termin. Die unabhängige Rechnung ergab 1.200 − 100 − 110 = 990 € Nettozufluss. Der Sollwert wurde entsprechend korrigiert.

**Dateien.** Neu unter `backend/retirement/` sind `__init__.py`, `inputs.py`, `schedule.py`, `costs.py`, `simulation.py`, `metrics.py` und `comparison.py`. Hinzu kommen `backend/tests/test_retirement_reference.py` und `backend/tests/test_retirement_limits.py`. Im Worktree ergänzt wurden [Entwicklungsbericht](berichte/008.2a/Artur.md), [Referenzfälle](berichte/008.2a/Referenzfaelle.md), PROJECT.md, ROADMAP.md, CHANGELOG.md und dieses Tagebuch.

**Prüfungen.** 21 Tests für R01 bis R20 und 51 ergänzende Prüfungen bestanden. Insgesamt 72/72 Kernprüfungen in 0,46 Sekunden und 115/115 Backend-Tests einschließlich des Kerns in 23,16 Sekunden. 18/18 Frontend-Tests, Lint und Build erfolgreich. Die zusätzlichen Tests von 008.1 liegen auf einem separaten Branch. Keine neuen Docker-, Browser- oder PDF-Tests. Die fachliche Freigabe der Modellvorgaben ist von einer persönlichen Abnahme der fertigen Implementierung zu unterscheiden.

**Beiträge und Ausarbeitung.** Artur verantwortete die fachlichen Anforderungen und Freigabe. Codex prüfte Git, erstellte die Sicherung, implementierte und testete die Module und erfasste die Nachweise. Für Marius ist kein Beitrag zu diesem Kern dokumentiert. Die Präsentation kann an 100 und 125 € monatlich über 30 Jahre zeigen, dass 9.000 € Mehrbeitrag keinen Renditevorteil darstellen. Offen bleiben persönliche Abnahme, gemeinsames Review und die spätere Integration mit geprüften Quellen und Zugriffsrechten.

## 22.12.2026 · 008.2b · Variante C in der Kundenakte

**Auftrag und Ausgangslage.** Artur beauftragte laut Codex-Auftrag-008.2b.md die Verbindung des lokalen Rechenkerns 008.2a-1 mit einem geführten Vergleich. Codex glich die Branches ab, sicherte 72 Dateien mit Prüfsummenvergleich und arbeitete auf feature/altersvorsorge-rechenkern, Basis 02d28be. Marius’ Bereiche und der getrennte Versicherungsspiegel blieben unberührt. Keine Mitarbeit von Marius an dieser Änderung belegt.

**Ergebnis und technische Entscheidung.** React bietet zwei bis fünf Produktspalten, private Vorlagen, Übernahme mit Vorschau, Kundenansicht und erneutes Öffnen. Flask prüft Rechte, berechnet, kontrolliert Warnungen und speichert jeden Stand als eigene Version. In backend/scenarios.py folgt auf die Begründung `comparison = web.compare(comparison.inputs, confirmation)`. So erhält das Frontend nur nach erfolgreicher erneuter Prüfung die Kennzahlen. Für den Vortrag am 21.01.2027 zeigen 9.000 € Mehrbeitrag bei null Ertrag, warum ein höheres Endkapital allein keinen Renditevorteil belegt.

**Dateien und KI-Einsatz.** Codex erstellte API, Modelladapter, React-Ansicht und Tests. Betroffen sind backend/app.py, auth.py, scenarios.py, retirement/web.py, drei Backend-Testdateien, frontend/src/Customers.jsx und die vier Vorsorgedateien, frontend/tests/retirement.test.js, Dockerfiles, Backend-Bauliste, Compose-Demo, LF-Regeln und zentrale Dokumente. Vollständige Zuordnung im [Bericht](berichte/008.2b/Artur.md).

**Probleme, Lösungen und Prüfungen.** Import auf Windows präzisiert, Tabellenerwartungen erweitert, zu großen Testrequest auf echte Eingaben begrenzt, mobile Auswahl beschriftet und alte Liste vor Wiederöffnung entfernt. Zertifikatsfehler beim Paketdownload führten zur Verwendung festgelegter Basisimages und des Build-Caches. Kein kalter Download nachgewiesen. Abschließend 121/121 Backend einschließlich 72/72 Kern und 23/23 Frontend, Lint, Build und beide Compose-Dateien in beiden Schreibweisen erfolgreich. Reguläre Images gebaut und Demoausschluss geprüft. Isolierte Demo auf 8092 mit eigenem Volume. Edge bei 1366 und 390 Pixeln bestanden, einschließlich Versionswechsel, Vollbild, Honoraren und P10 mit 2.324,67 € Ablauf. Keine physische Geräteprüfung.

**Offen.** Gemeinsame persönliche Prüfung 008.2a/b durch Artur, weiterhin 71 frühere Prüfungen. Marius’ Abnahmen, Review, Integration über berechtigte Konzeptversionen und spätere Diagramme/PDF bleiben offen. Kein Commit, Push oder Merge.

## 22.12.2026 · Nachtrag 008.2b · Jahresangaben während der Abnahme

Artur bestätigte im Chat die Schritte 1 bis 4 (Beitragswarnung, Angleichen, Rückgängig, bewusstes Beibehalten). Bei Schritt 5 wünschte er Jahre statt Monate, insbesondere für die Bewertungsdauer. Schritt 5 und die Gesamtabnahme bleiben offen.

Codex änderte frontend/src/retirement.js, RetirementParts.jsx, retirement.css und frontend/tests/retirement.test.js. Laufzeit, Beitragsdauer, Bewertungsdauer, Verteilung der Abschlusskosten und Finanzierungsdauer verwenden Jahre mit optionalen Restmonaten. Die Kundenansicht und Übernahmevorschau nutzen dieselbe Einheit. Das Problem angebrochener Jahre löst die Zerlegung in ganze Jahre und Restmonate. Aus retirement.js für den Vortrag etwa 'rest:months%12'. So bleiben alle 1.201 Modellwerte von 0 bis 1.200 Monaten exakt darstellbar. Unveränderte API und Speicherung, keine Migration. Buchungstermine und monatliche Raten behalten ihre fachliche Einheit.

24/24 Frontend-Tests, Lint, Build und Docker-Frontend erfolgreich. Edge mit 1.366 und 390 Pixeln prüfte die Anzeige von 30 Jahren, Warnungen, Angleichung, Kundenansicht, Honorarfall und P10 (2 Jahre, 1 Jahr Verteilung, 2.324,67 € Ablauf). Bewertungsdauer von 1 Jahr und 6 Monaten bei 100 € monatlich und 2,5 % ergab 45 € Alpha. Backend unverändert und in diesem Nachtrag nicht erneut getestet. Weitere Nachweise in PROJECT, ROADMAP, CHANGELOG, PROJEKTTAGEBUCH und berichte/008.2b/Artur.md. Kein Beitrag von Marius zu dieser Anpassung belegt. Keine Veröffentlichung.

## 22.12.2026 · Gemeinsame Prüfrunde 008.2a und 008.2b beendet

Artur bestätigte im Chat die Schritte 1 bis 11 und die Jahresangaben. Nach den Schritten 1 bis 4 folgten die Warnung bei 130 €, Speichern und Wiederöffnen, Versionsschutz, Produktwechsel, externes Honorar, Kostenfall P10 und Kundenansicht mit Vollbild. Auf die Aufgabe zu eigenen Produktvorlagen (Schritt 12) antwortete Artur „keine tests mehr passt alles“. Damit endete die Runde mit positiver Gesamtrückmeldung. Die Durchführung des Vorlagentests und aller separaten Referenzfälle aus 008.2a ist damit nicht einzeln belegt. Keine weiteren Prüfungen angesetzt. Die persönliche Abnahme durch Marius bleibt offen.

Codex dokumentierte die Rückmeldungen aus dem Chat in diesem Tagebuch, den beiden Berichten, ROADMAP.md und CHANGELOG.md. Keine Codeänderungen, daher kein neuer Codeausschnitt. Ein erster Schreibversuch scheiterte am Anführungszeichen in PowerShell und wurde mit Python wiederholt. Keine erneuten Tests und kein neuer Beitrag von Marius belegt. Für die Ausarbeitung sind die auf Arturs Wunsch geänderte Zeiteinheit und die Trennung von technischer Prüfung und persönlicher Rückmeldung relevant. Review und Veröffentlichung bleiben getrennte Schritte.

## 22.12.2026 · 008.2a/b · Vorbereitung des gemeinsamen Commits

Artur beauftragte die Vorbereitung auf dem bestehenden Feature-Branch und behielt die Freigabe für Commit und Push vor. Codex prüfte die Git-Referenzen, vorhandenen Module, Abnahmerückmeldungen und den Inhalt der vorgesehenen Dateien. Quelle sind der Chat, die beiden Entwicklungsberichte und der Git-Abgleich. Basis 02d28be wie origin/main, Versicherungsspiegel und PR-Kopf e679c50. Keine neue veröffentlichte Arbeit von Marius in diesen Referenzen erkennbar. Sein lokaler Stand ist unbekannt.

Codex korrigierte ältere Planungsangaben in PROJECT.md und ROADMAP.md, einen Markdown-Zeilenumbruch im Bericht 008.2a und ergänzte den Integrationshinweis im Bericht 008.2b sowie diesen Nachtrag. 35 Dateien gezielt vorgemerkt. Keine neue Funktion und keine erneute Test- oder Abnahmerunde. Schritte 1–11 und Jahresangaben bestätigt, Schritt 12 ohne Einzelbestätigung. Die bisherigen Nachweise bleiben getrennt von dieser Prüfung.

Relevanter Prüfbefehl ist `git diff --cached --name-status`. Der Dateivergleich mit 008.1 zeigte zwölf Überschneidungen, darunter zehn voraussichtliche Textkonflikte. Im [Bericht](berichte/008.2b/Artur.md) sind die Stellen für das gemeinsame Review dokumentiert. Für die Ausarbeitung zeigt die Trennung von Index, eigenständiger Funktionsprüfung und späterer Integration, weshalb auch einzeln geprüfte Module gemeinsam geprüft werden müssen. Keine zusammengeführten Branches, keine Veröffentlichung. Freigabe und Abstimmung bleiben offen.

## 28.12.2026 · 008.4 · Gemeinsame Systemintegration nach Vorbereitung am 22.12.

**Ausgangslage und Auftrag.** Artur erlaubte die lokale Integration der veröffentlichten Stände e679c50 und 82b35e8 auf Basis 02d28be. Ziel waren beide Werkzeuge in derselben Kundenakte bei unveränderten bisherigen Worktrees. Die erneute Remote-Prüfung zeigte die drei erwarteten Branches und den Kopf von PR #1. Externe Sicherung der 14 lokalen Dokumente mit SHA-256 erneut geprüft.

**Ergebnis und Entscheidung.** Separater Worktree integration/beraterwelt-008, Fast-Forward auf 008.1, dann Merge mit --no-commit. 16 Konfliktblöcke in zehn Dateien fachlich aufgelöst. In frontend/src/Customers.jsx ersetzt `planned.has(section)` die Positionsprüfung, damit beide aktiven Register sichtbar bleiben. In backend/app.py sind die Registrierungen beider Werkzeuge erhalten. Keine neue Fachfunktion. Die beiden veröffentlichten Tagebuchfolgen sind vollständig erhalten.

**Dateien.** [Integrationsbericht](berichte/008.4/Artur.md) mit Konflikttabelle, Tests und Quellenauszügen sowie [Übergabe für Marius](berichte/008.4/UEBERGABE-MARIUS.md). Betroffen sind Flask-App, Dockerfile, beide Schemaerwartungen, Kundenakte, README, PROJECT, ROADMAP, CHANGELOG, ZUSAMMENARBEIT und dieses Tagebuch. Dazu .gitattributes, reguläre Compose-Portwahl, frontend/tests/insurance_demo.py sowie neue Skripte backend/tests/integration_0084.py und frontend/tests/integration_demo.py. Die Feature-Module und zugehörigen Berichte beider Eltern bleiben erhalten.

**Technische Prüfungen.** 128/128 Backend einschließlich separat wiederholter 72 Kernprüfungen, 28/28 Frontend, Lint, Build und Abhängigkeiten erfolgreich. Vier isolierte Ausgangszustände auf 17 Tabellen geprüft, 28 Fremdschlüssel und 41 API-Methoden/Pfad-Kombinationen. Keine verlorenen Testzeilen oder Versionsstände. Beide Compose-Konfigurationen und Schreibweisen validiert. Docker Desktop musste bei Fortsetzung gestartet werden. Vier gesunde Container auf zwei getrennten Projekten, Frontends 8082 und 8083. Alle 17 technischen Browserpunkte in Edge bestanden, darunter PDFs, 9.000 € Mehrbeitrag und Rechte nach Übergabe. Nach erfolgloser Wildcard-Auswahl die beiden mathematischen Testdateien explizit aufgerufen. Im neuen Browserlauf die Pflichtfeldsuche und den erwarteten Eurotext korrigiert und wiederholt.

**Beiträge und Hochschulbezug.** Quellen sind Arturs Auftrag, Git-Historie, Integrationsplan und technische Läufe. Artur definierte die Freigabe. Codex führte Zusammenführung, Tests und Dokumentationsentwurf aus. Kein eigener Beitrag von Marius zu diesem Lauf belegt. Für die Präsentation zeigen Registerlogik und Migrationstabelle, weshalb isolierte Modultests durch gemeinsame Prüfungen ergänzt werden.

**Offen.** 82 persönliche Prüfungen unverändert, Schritt 12 zu 008.2a/b nicht separat bestätigt. Arturs Integrationsabnahme, Marius’ Prüfungen und Abstimmung zu 009/010 stehen aus. Kein Abschlusscommit, Push, PR-Eingriff oder Deployment. Vor Veröffentlichung separate Freigabe einholen.

## 28.12.2026 · Nachtrag zu 008.4 · Persönliche Abnahme und Darstellungsänderungen

**Anlass und Beiträge.** Artur bestätigte im Anschlussauftrag die [zehn persönlichen Prüfschritte](ABNAHME-008.4.md) und meldete zwei Darstellungsfehler. Damit sind projektweit 92 Schritte bestätigt. Codex übersetzte die Rückmeldung in Anzeigeänderungen, ergänzte Regressionstests und wiederholte die technischen Prüfungen. Marius’ persönliche Abnahmen stehen aus. Die GitHub-Abfrage zeigte weiterhin main 02d28be, Versicherungsspiegel und PR-Kopf #1 e679c50 sowie Altersvorsorge 82b35e8. Keine weiteren veröffentlichten Branches oder PR-Köpfe sichtbar. Lokale Arbeit von Marius ist daraus nicht ableitbar.

**Ursache und Lösung.** Die Beschriftung verwendete immer die Mehrzahl. Feste Trennzeichen blieben auch bei leerem Tarif, fehlender Nummer oder fehlendem Beginn stehen. In `frontend/src/insuranceData.js` wählt `count === 1 ? ' Vertrag' : ' Verträge'` die korrekte Form. Die Funktion contractDetails entfernt leere Teile vor `.join(' · ')`. Die PDF-Ausgabe gruppiert Maßnahme und optionale Produktdaten entsprechend. Kein Eingriff in Speicherung, Berechnungen oder Rechte.

**Dateien.** Insurance.jsx, InsuranceForms.jsx, InsuranceView.jsx, insuranceData.js, insurance.test.js, backend/insurance_pdf.py und backend/tests/test_insurance.py. Ergänzt wurden Abnahmeprotokoll, Integrationsbericht, Übergabe für Marius, Projekttagebuch, Roadmap, Projektkonzept, Änderungsprotokoll, README und Zusammenarbeit.

**Nachprüfung.** 129/129 Backend-Tests einschließlich 72/72 erneut separat geprüfter mathematischer Tests, 30/30 Frontend-Tests, Lint, Build und pip check erfolgreich. Alle vier isolierten Datenbankübergänge erhalten vorhandene Zeilen und Versionen bei 17 regulären Tabellen, 28 Fremdschlüsseln und 41 API-Methoden/Pfad-Kombinationen. Beide Compose-Dateien in beiden Schreibweisen validiert, neu gebaut und gestartet. Alle vier Container gesund. Startseite und Status jeweils HTTP 200, Demo-Endpunkt regulär 404 und in der Demo 200. Beide Browserabläufe mit den 17 technischen Punkten erneut erfolgreich. Zusätzlicher Edge-Lauf mit 0, 1 und 2 Verträgen ohne Tarif und Vertragsnummer erfolgreich. Nur fiktive Daten im Demo-Volume. Der nur lesbare pip-Cache im Container verhinderte keine Prüfung.

**Hochschulbezug und nächste Schritte.** Für die Ausarbeitung zeigen die 10 persönlichen Schritte und drei neuen automatisierten Tests, wie Rückmeldungen aus einer Abnahme gezielt überprüft werden. Die Nacharbeiten erhöhen die persönliche Zählung nicht. Der lokale Merge ist zum Commit vorbereitet. Separate Freigaben für Abschlusscommit und Veröffentlichung, gegenseitiges Review sowie Abstimmung zu 009/010 stehen aus.

## 28.12.2026 · 008.2c · Vorsorgevergleich präsentieren und ausgeben

**Auftrag und Ausgangspunkt.** Artur wählte eine scrollbare Übersicht, geführte Kundenpräsentation und PDF mit übereinstimmenden Rechenergebnissen. Der GitHub-Abgleich bestätigte den offenen PR #2 auf 97d8ded. Die Implementierung liegt ausschließlich im eigenen Worktree auf feature/altersvorsorge-praesentation. Nach Eingang der Auftragsdatei wurde der provisorische Branchname an die Vorgabe angepasst.

**Lösung und Dateien.** In backend/scenarios.py und backend/retirement/report.py entstehen berechtigte, freigegebene Ergebnisdaten. backend/retirement/pdf.py rendert sie im Speicher. In frontend/src verbinden Retirement.jsx, VorsorgeReport.jsx, VorsorgeReport.css und api.js Auswahl, Diagramme, Wertetabellen und Download. Neue bzw. angepasste Tests sind test_reports.py, integration_0084.py, report.test.js, integration_demo.py und retirement_demo.py. Dazu README, PROJECT, ROADMAP, CHANGELOG, ABNAHME-008.2c, dieses Tagebuch und [Arturs Bericht](berichte/008.2c/Artur.md).

**Begründung.** Im Bericht ruft `web.summary(simulate(web.scenario(dict(products[i], market=rate))))` den bestehenden Kern mit ausschließlich geänderter Rendite auf. Die gespeicherte Basis bleibt erhalten. Der Browser zeichnet das Ergebnis. Der PDF-Renderer verwendet dieselbe freigegebene Struktur. Private Begründungen gehören in keine Kundenausgabe.

**Probleme und Nachweise.** Leere PDF-Folgeseiten führten zu sechs fehlgeschlagenen neuen Tests. Abstände und Jahrestabellen angepasst. Breitenproblem der mobilen Auswahl bei langen Produktnamen korrigiert. Fokus bei Rückkehr erst nach Laden der Übersicht setzen. Nachprüfung erfolgreich mit 140 Backend-Tests einschließlich 72 mathematischer Prüfungen, 33 Frontend-Tests, Lint, Build, vier isolierten Migrationen und Docker in beiden Betriebsarten. Bestehende Browserabläufe und neue Vergleichsfälle bestanden. Alle 40 Seiten der fünf Beispielberichte visuell geprüft. Poppler meldete fehlende Ersatzschriften ohne sichtbaren Ausfall in den Beispielen. Projektorauflösung im Browser simuliert.

**Beiträge und Seminar.** Artur gab Anforderungen und Prüfwerte vor. Codex implementierte, prüfte und dokumentierte. Quellen sind Auftrag 008.2c, Integrationsbericht und Testläufe. Keine Arbeit von Marius für diesen Schritt belegt. Für den 21.01.2027 zuerst 9.000 € Mehrbeitrag erklären, dann gleiche Einzahlungen zeigen und 720 € Beitragskosten isolieren. Bei 6 % Marktannahme veranschaulichen 1.949,03 € Endwertabstand zusätzlich entgangene Wertentwicklung.

**Offen.** Arturs schrittweise Abnahme von 008.2c und Marius’ persönliche Prüfungen. Weiterhin 92 persönliche Schritte. Keine Veröffentlichung, kein Commit und keine Zusammenführung.

## 28.12.2026 · Nachtrag 008.2c · Technische Nachprüfung zur Abnahme

**Anlass und Ziel.** Artur bat im Auftragsverlauf um eine Bestätigung der technischen Prüfungen und einen fiktiven Vergleich mit zwei Produkten. Codex prüfte den vorhandenen Umfang und verwendete die vorbereitete Version 1 in Paul Beispiels Demo-Akte. Dadurch bleiben die Prüffälle reproduzierbar. Keine fachliche Änderung. Für Marius ist in diesem Schritt kein Beitrag belegt.

**Nachweise und Grenzen.** Der erste Sandbox-Lauf stockte am temporären Testordner und wurde beendet. Mit Schreibzugriff auf den separaten Worktree bestanden alle 140 Backend-Tests und vier isolierte Migrationstests. 33 Frontend-Tests, Lint, Build, pip check und vier Compose-Validierungen bestanden. Beide Demo-Dienste gesund, Startseite, Status und Demo-Anmeldung per GET mit HTTP 200 erreichbar. React meldete beim statischen Test eine Warnung zum SVG-Titel. Die vollständigen Browser- und Mobiltests stammen aus dem vorigen Lauf. Die fünf PDF-Ausgaben wurden erneut mit den gerenderten Vorlagen verglichen und alle 40 Seiten visuell nachgeprüft.

**Beleg für die Ausarbeitung.** In `backend/tests/test_reports.py` prüft `assert view == write(a, BASE+"/report", body).json` die Gleichheit von Kunden- und Beraterausgabe. Der zusätzliche PDF-Textvergleich kontrolliert die ausgegebenen Beträge. Für die Präsentation zeigt das Beispiel, warum 25 € mehr pro Monat über 360 Monate zu 9.000 € mehr Kapital bei identischem Ertrag führen.

**Dokumentation und offen.** Nachtrag in PROJEKTTAGEBUCH.md, berichte/008.2c/Artur.md, ROADMAP.md und CHANGELOG.md. Quellen sind Arturs Prüfauftrag, die lokalen Testausgaben und die gespeicherten Browser- und PDF-Nachweise. Die SVG-Warnung, persönliche Abnahme und Veröffentlichung bleiben offen. Keine neuen persönlichen Prüfpunkte gezählt.

## 28.12.2026 · Nachtrag 008.2c · Auswahl für die persönliche Prüfung

**Korrektur zum vorigen Eintrag.** Beim Öffnen der Demo war der ursprüngliche Vergleich bereits als Version 2 abgeschlossen. Um diesen Stand zu erhalten und für die von Artur gewünschte Abnahme die Beitragsangleichung zu ermöglichen, legte Codex einen getrennten fiktiven Vergleich mit zwei Produkten in derselben Demo-Akte an. Quelle ist die im Browser geprüfte Finanzanalyse von Paul Beispiel. Der erneute Aufruf von „Berechnet · Version 1“ zeigte 36.000 € und 45.000 € bei jeweils 0 € Ertrag. „Abgeschlossen · Version 2“ blieb separat sichtbar. Für die Präsentation den berechneten Eintrag wählen. Änderungen nur an lokalen Demo-Daten, diesem Tagebuch und dem Bericht. Kein neuer Programmcode, keine persönliche Wertung und kein Beitrag von Marius zu diesem Prüfschritt belegt.

## 28.12.2026 · 008.2d · Interaktive Beratung und Kostenwirkung

**Auftrag und Ausgangspunkt.** Artur beauftragte die Optimierung der uncommittierten 008.2c-Oberfläche und lieferte Kontrollfälle A bis E. Im Worktree von `feature/altersvorsorge-praesentation` lag HEAD auf 97d8ded. Alle 19 lokalen Änderungen und sieben angrenzende Quellen wurden vor Bearbeitung gesichert und per SHA-256 verglichen. Ausgangstest 140 Backend- und 33 Frontend-Tests bestanden. Die optionale sechste Präsentationsseite bestand bereits.

**Ergebnis und Entscheidung.** Regler und genaue Werteingabe steuern temporäre Kopien einzelner oder aller Varianten. Nach 240 ms ohne Eingabe wird die Vorschau angefordert. Überholte Antworten verfallen. Kundenansicht und PDF erfordern eine Freigabe. Die Warnungsbestätigung für die Simulation gilt 15 Minuten und nur für den geprüften Stand. Keine Schemaänderung. In `backend/retirement/whatif.py` berechnet `simulate(replace(actual, costs=retained, transfer=actual.initial))` den Gegenlauf ab Stichtag mit identischen Zahlungen. Die Kapitaldifferenz abzüglich entfallener interner Kosten erklärt die geänderte Wertentwicklung. Finanzierung und externe Honorare bleiben separat.

**Probleme und Nachweise.** Einen mehrteiligen SVG-Titel durch einen Text ersetzt, Hilfsfunktionen für React ausgelagert, abgeschnittene Mobilachse an die verfügbare Breite angepasst und den Umbruch der PDF-Tabelle für fünf Produkte korrigiert. Der erste Konsolencheck beanstandete die erwartete Sitzungsprüfung vor der Anmeldung. Der erste Ablauf-Test beeinflusste auch die Sitzung. Der korrigierte Test datiert ausschließlich die Bestätigung zurück. Im Endlauf bestanden 149/149 Backend-Tests einschließlich 72 mathematischer Fälle, 37/37 Frontend-Tests, Lint, Build, vier isolierte Migrationen, beide Compose-Schreibweisen und Betriebsarten. Edge prüfte 1366 × 768 und 390 × 844, Maus, simulierten Touch, Tastatur, Vollbild, schnellen Wechsel und verspätete Antwort. A bis D stimmten in Übersicht, Präsentation und PDF überein. E änderte die Kaufkraft. Rückkehr zu C bestätigt. Sechs Testberichte mit insgesamt 47 Seiten visuell geprüft. Poppler meldete fehlende Ersatzschriften ohne sichtbaren Ausfall in den Beispielen. Kein physisches Mobilgerät, Beamer oder Drucker getestet.

**Dateien, Quellen und Beiträge.** Backend in scenarios.py, whatif.py, report.py und pdf.py. React in Retirement.jsx, RetirementParts.jsx, VorsorgeReport.jsx und zugehörigem CSS, VorsorgeSimulation.jsx und useReport.js. Prüfungen in test_reports.py, report.test.js und retirement_demo.py. Dokumentation in README, PROJECT, ROADMAP, CHANGELOG, diesem Tagebuch, [Abnahmevorbereitung](ABNAHME-008.2d.md) und [Bericht](berichte/008.2d/Artur.md). Quellen sind Arturs Auftrag vom 28.12., die bisherigen Berichte und technische Testausgaben. Artur gab Ziele, Sollwerte und Prüffrage vor. Codex sicherte, implementierte, prüfte und dokumentierte. Kein Beitrag von Marius zu 008.2d belegt.

**Hochschule und nächste Schritte.** Für den Vortrag am 21.01.2027 die 720 € internen Abzüge aus C zeigen, dann 6 % in D wählen und die 1.229,03 € entgangene Wertentwicklung erklären. Zum Nachweis der unveränderten Basis auf C zurücksetzen. Für die schriftliche Arbeit den Unterschied zwischen einer Gegenrechnung je Vertrag und einem Vergleich zweier verschiedener Zahlungspläne festhalten. Persönliche Abnahmen von 008.2c und 008.2d sowie Marius’ Prüfungen offen. Zählung unverändert bei 92. Keine Git-Veröffentlichung.

## 29.12.2026 · Nachtrag zu 008.2d vom 28.12. · Persönliche Abnahme übersprungen

Artur entschied im Chat, die vorbereitete persönliche Abnahme von 008.2d diesmal zu überspringen. Die erste Frage blieb ohne Wertung. Die 92 bestätigten persönlichen Prüfschritte bleiben unverändert. Arturs Abnahme von 008.2c und die Prüfungen von Marius bleiben separat offen. Für Marius ist zu diesem Nachtrag kein eigener Beitrag belegt.

Codex aktualisierte ABNAHME-008.2d.md, berichte/008.2d/Artur.md, ROADMAP.md, CHANGELOG.md und dieses Tagebuch. Der vorbereitete Ablauf bleibt als Beispiel erhalten. Die GitHub-Abfrage gelang nach einem DNS-Fehler beim erneuten Abruf. Keine Änderungen an Code oder Konfiguration, daher keine neuen Codeauszüge oder Testläufe. Die 149 Backend- und 37 Frontend-Tests gehören zum technischen Lauf vom 28.12. Für Ausarbeitung und Vortrag getrennt ausweisen, welche Ergebnisse technisch geprüft wurden und wofür ein persönliches Urteil vorliegt.

## 29.12.2026 · 008.2c und 008.2d · Gemeinsame Veröffentlichung vorbereiten

**Auftrag und Ausgangspunkt.** Artur beauftragte die technische Nachprüfung und das Vormerken der beiden lokalen Aufträge auf `feature/altersvorsorge-praesentation`. Der Ausgangscommit 97d8ded entspricht PR #2. GitHub meldete PR #1 als offenen Entwurf und PR #2 als offen und prüfbereit. Beide waren konfliktfrei. Der Vergleich mit main enthält auch die drei vorangehenden Integrationscommits. Deshalb die 25 Dateien für die fachliche Prüfung zunächst gegen PR #2 abgrenzen. Keine Änderungen anderer Entwickler übernommen.

**Vorgehen und Ergebnisse.** Codex prüfte Dateiinhalte und Pfade, führte die technischen Läufe durch und ergänzte die Dokumentation. Der erste GitHub-Abruf scheiterte an der Namensauflösung, der erneute Zugriff mit Netzwerkfreigabe gelang. Für die Docker-Prüfung verwendete Codex eigene Volumes und Ports. Die Bindung in `docker-compose.demo.yml` lautet `127.0.0.1:${DEMO_PORT:-8081}:80`. Die Tests liefen mit DEMO_PORT=8097. So blieben die Daten der Vorführung getrennt. Die Anwendungslogik blieb unverändert.

149 Backend- und 37 Frontend-Tests, vier Datenbankübergänge, Lint, Build und drei Browserläufe bestanden. Beide Compose-Konfigurationen und der Neustart mit unveränderten fiktiven Kundendaten und Vergleichsversionen waren erfolgreich. Sechs PDF-Ausgaben automatisiert verglichen. Die frühere Sichtprüfung wurde nicht neu gezählt. Zwei überflüssige Leerraumstellen in VorsorgeReport.jsx und im Bericht 008.2d bereinigt. Wiederholte Frontend-Prüfung erfolgreich, JavaScript-Build bytegleich. Weitere Dokumentationsänderungen in PROJECT.md, ROADMAP.md, CHANGELOG.md, diesem Tagebuch und dem Bericht 008.2c. [Detailnachweise](berichte/008.2d/Artur.md).

**Beiträge, Hochschulbezug und offene Punkte.** Quellen sind Arturs Auftrag und Verzicht auf die persönliche Prüfung von 008.2d, Git- und GitHub-Abfragen sowie die lokalen Prüfausgaben. Marius ist für diesen Vorgang kein neuer veröffentlichter Beitrag zuzuordnen. In Vortrag und Ausarbeitung technische Nachweise und persönliche Bewertungen getrennt ausweisen. 92 bestätigte Schritte, 008.2c und Marius’ persönliche Prüfungen offen. Commit, Push, PR und Integration wurden nicht durchgeführt. ZIP und Startprüfung der endgültigen Abgabe bleiben offen.

## 29.12.2026 · 008.3 · Vom Kundengespräch zur statischen PDF

**Aufgabe und Ausgangspunkt.** Artur stellte das Auftragsdokument und das PDF-Muster bereit. Die Beraterwelt soll mit dem Download enden. Codex prüfte die Vorarbeiten und wählte den veröffentlichten Commit b33d8c6 aus PR #3 mit den Funktionen aus PR #2. Neuer Worktree auf `feature/beratungsdokumentation`. Die fünf lokalen Nachträge zur vorherigen Veröffentlichung blieben im bisherigen Worktree erhalten. Die GitHub-Abfrage ergab keine neuen veröffentlichten Änderungen von Marius. Seine Bereiche 009/010 blieben unberührt.

**Umsetzung und Entscheidung.** Der vierstufige Editor nimmt nach Auswahl eines Gesprächs eine Kopie der Angaben auf. Das Backend kontrolliert die Zuordnung zum Kunden und die Rolle bei jeder Route. Die Ausgabe verwendet nur ausdrücklich vorgesehene Felder. Für eine exakte spätere Wiedergabe speichert die neue Tabelle den Datenstand zusammen mit den PDF-Bytes. Der zusätzliche Speicherbedarf ist der Preis für die unveränderte Ausgabe nach einer Quellenänderung. In `backend/documents.py` folgt auf die erfolgreiche PDF-Erzeugung `doc.finished, doc.shared, doc.pdf = when, g.data["shared"], content`. Erst danach wird die Transaktion bestätigt. Korrekturen erhalten eine neue verknüpfte Version. Die Kundenaussage „Noch offen“ bleibt bei der Fertigstellung erhalten.

**Probleme, Lösungen und Prüfungen.** Zuerst schlug die SQLAlchemy-Deklaration der verzögert geladenen Datei fehl. Die ORM-Funktion deferred behob den Fehler. Die Browserprüfung wurde auf den Reiter der Akte und das konkrete Gesprächsfeld eingegrenzt. Hilfsfunktionen für React wurden nach einem Lint-Hinweis ausgelagert. Der Seitenwechsel vor der Empfehlung verhindert im Muster eine isolierte Unterschriftsseite. Ein Prüfvergleich musste Zeilenumbrüche im langen Text berücksichtigen. Endstand 159/159 Backend-, 41/41 Frontend-Tests, Lint, Build, 5/5 isolierte Datenbankübergänge und vier Browserabläufe erfolgreich. 18 Tabellen, 32 Fremdschlüssel, 52 API-Methoden/Pfade. Beide Docker-Varianten geprüft. Vier Ausgaben mit acht Seiten visuell und anhand extrahierten Textes geprüft, fiktive Musterdatei bytegleich zur Endfassung im Demo-Volume. Es gab keinen Test mit einem externen Unterschriftentool.

**Dateien und Beiträge.** Codex erstellte im Backend documents.py, document_form.py, document_pdf.py und test_documents.py, ergänzte app.py, auth.py, Dockerfile, .dockerignore sowie die Tests integration_0084.py, test_auth.py und test_database.py. Im Frontend änderte Codex Customers.jsx und ergänzte Documentation.jsx, Documentation.css, documentFields.js, documents.test.js und documents_demo.py. Dokumentation in .gitignore, PROJECT.md, README.md, ROADMAP.md, CHANGELOG.md, diesem Tagebuch, [Entwicklungsbericht](berichte/008.3/Artur.md) und [Abnahmeprotokoll](ABNAHME-008.3.md). Quellen sind Arturs Auftrag, die Struktur des Musters, Git- und GitHub-Abfragen sowie die technischen Testläufe. Keine Arbeit von Marius an diesem Schritt belegt.

**Präsentation und offene Aufgaben.** Für den Vortrag am 21.01.2027 den Weg vom gewählten Gespräch über die Flask-Prüfung bis zum gespeicherten PDF zeigen. Für die Ausarbeitung die Versionsstrategie und den Unterschied zwischen Kundenentscheidung, technischer Fertigstellung und einer externen Unterschrift erläutern. Persönliche Abnahmen 008.2c und 008.3 offen, 008.2d übersprungen, unverändert 92 persönliche Prüfschritte. Marius’ Prüfungen und Abstimmung der parallelen Dokumentation stehen aus. Keine Veröffentlichung von 008.3.

## 29.12.2026 · 008.3 · Persönlicher Prüfschritt 1 bestanden

Artur bestätigte im Chat den ersten Schritt des [Abnahmeprotokolls](ABNAHME-008.3.md). Er konnte die Musterdatei im eigenen Unterschriftentool öffnen und beide Unterschriften ohne Textüberdeckung platzieren. Dies belegt die Nutzbarkeit der Freiflächen für das geprüfte Beispiel. Die Gesamtzahl steigt von 92 auf 93. Für Marius liegt keine neue Rückmeldung vor.

Codex aktualisierte das Protokoll, den Bericht für 008.3, ROADMAP.md, CHANGELOG.md und dieses Tagebuch. Die Demo antwortete auf Port 8101 mit HTTP 200. Version 1 mit PDF und Version 2 als Entwurf wurden lesend geprüft. Keine Probleme, Änderungen an Code oder Konfiguration oder erneuten Testläufe. Für den Vortrag die Grenze zwischen PDF-Download und externer Unterschrift erläutern. Als Nächstes die Versionsliste persönlich prüfen.

## 29.12.2026 · 008.3 · Nachtrag zur persönlichen Prüfung und Veröffentlichungsvorbereitung

**Anlass und Nachweis.** Artur bat im Chat um den Abgleich vor dem Commit. Artur bestätigte 4/4 Einzelprüfungen in Schritt 1 und 6/6 in Schritt 2. Zu Schritt 3 gab er eine positive Gesamtrückmeldung ohne Einzelbestätigungen. Keine Verbesserungswünsche. Projektweit sind 92 + 4 + 6 = **102** manuelle Einzelprüfungen bestätigt. Marius’ persönliche Prüfungen stehen aus. Die vorläufige Zählung 93 im vorigen Eintrag enthielt bereits die Unterschriftenprüfung. Sie ist Teil der vier Prüfungen und wird nicht erneut addiert. Für Marius ist in diesem Arbeitsschritt kein neuer Beitrag belegt.

**Arbeitsergebnis.** Codex ergänzte ABNAHME-008.3.md, berichte/008.3/Artur.md, ROADMAP.md, CHANGELOG.md und dieses Tagebuch. Keine funktionalen Änderungen bei der Vorbereitung. Für den Commit sind 25 Projektdateien vorgesehen. In der Prüfung fanden sich nur fiktive Beispiele und technische Testwerte, keine Hinweise auf echte Kundendaten oder Zugangsdaten. Datenbanken, Sicherungen, Screenshots und PDFs bleiben außerhalb der Auswahl.

**Technik und Hochschule.** Das Beispiel aus `backend/documents.py` zeigt, welche Angaben beim Abschluss gemeinsam gespeichert werden.

```python
doc.finished, doc.shared, doc.pdf = when, g.data["shared"], content
```

Der fest gespeicherte PDF-Inhalt macht die Endfassung auch nach Änderungen der Kundenakte reproduzierbar. Im Vortrag lassen sich Endfassung und separater Korrekturentwurf gegenüberstellen. Die Ausarbeitung kann persönliche Bewertungen, automatisierte Funktionsprüfungen und den technischen Nachweis per Prüfsumme getrennt bewerten.

**Erneute Prüfungen durch Codex.** 159/159 Backend- und 41/41 Frontend-Tests, fünf Migrationsfälle und vier Edge-Skripte bestanden. Lint, Build und Abhängigkeitsprüfung erfolgreich. Beide Compose-Konfigurationen mit beiden Schreibweisen validiert. Der automatische Docker-Adresspool war erschöpft. Separate freie Subnetze nur für den Prüflauf ermöglichten beide Builds und Starts ohne Eingriff in bestehende Netze. Die Demo-Route lieferte auf 8102 HTTP 200 und im Normalbetrieb auf 8103 HTTP 404. Nach Backend-Neustart stimmte die PDF-Prüfsumme von Version 1 mit dem Download überein, Version 2 blieb Entwurf. Nur die beiden Prüfprojekte wurden gestoppt. Frühere visuelle PDF-Prüfungen wurden nicht erneut gezählt.

**Git und offene Punkte.** Quellen sind lokale Git-Vergleiche, GitHub-Abfrage und Testausgaben dieses Laufs. Basis b33d8c6 entspricht PR #3. Drei offene PRs ohne gemeldeten Merge-Konflikt. Keine neue veröffentlichte Arbeit von Marius erkennbar. Vor Integration die fünf lokalen Nachträge von 008.2c/d einschließlich der Überschneidungen in Roadmap, Changelog und Tagebuch abgleichen. Mit Marius Dokumentpfad und Gesprächsstatus für die Verknüpfung abstimmen. Freigaben für Commit, Push und Merge stehen aus.
