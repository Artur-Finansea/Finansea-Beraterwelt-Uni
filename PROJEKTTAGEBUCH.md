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
