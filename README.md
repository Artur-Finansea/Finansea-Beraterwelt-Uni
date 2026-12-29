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

Das Terminal geöffnet lassen. In einem zweiten Terminal zeigt `docker compose ps` nach dem Start für beide Dienste `healthy`. Unter [localhost:8080](http://localhost:8080) erscheint die Anmeldung. [Die Status-API](http://localhost:8080/api/status) bleibt für die Healthchecks öffentlich. Das Dashboard zählt sichtbare aktive Kunden und alle zugänglichen Gespräche. Aufgaben sind in Planung.

## Lokaler Schnelllogin für die Abnahme (006.1)

Für den passwortlosen Rollenwechsel im Projektordner **nur die separate Datei** verwenden. Der normale Start oben aktiviert den Schnelllogin nicht.

```powershell
docker compose -p finansea-local-demo -f docker-compose.demo.yml up --build -d --wait
```

1. [Demo auf localhost:8081](http://localhost:8081) öffnen. Unter „Schnelllogin – Demo-Modus“ auf **Administrator**, **Artur** oder **Marius** klicken. Das normale Passwortformular bleibt verfügbar.
2. Unter „Kunden“ den Bestand prüfen. Die Demo erzeugt automatisch nur fehlende Demo-Konten. Für vier fiktive Kunden in einer neuen Demo das folgende Kommando ausführen. Wiederholungen überschreiben keine bestehenden Demo-Akten.

```powershell
docker compose -p finansea-local-demo -f docker-compose.demo.yml exec backend flask --app app demo-customers
```

3. „Abmelden“ wählen und mit einer anderen Rolle fortfahren. Vor der ersten Änderung sehen Admins bei frisch angelegten Beispieldaten vier Kunden, Artur und Marius jeweils zwei. Für die Abnahme von 006 weiter unten kann der Rollenwechsel auf Port 8081 verwendet werden.
4. Nach der Vorführung nur das Demo-Projekt beenden. Das eigene Volume bleibt erhalten.

```powershell
docker compose -p finansea-local-demo -f docker-compose.demo.yml down
```

**Nur für den eigenen Rechner mit fiktiven Daten.** Wer lokal Zugriff auf Port 8081 hat, kann sich dort auch als Admin anmelden. Keine echten Daten eintragen, keine Portweiterleitung oder öffentlichen Tunnel einrichten und diese Datei niemals für Azure einsetzen. Demo und Normalbetrieb haben getrennte Konten, Sitzungen und Daten. Passwortänderungen in der Demo wirken sich nicht auf Port 8080 aus. Wenn ein Demo-Konto gesperrt oder seine Rolle oder E-Mail geändert wurde, verweigert die Schnellwahl den Zugriff. Ein Neustart setzt das Konto nicht zurück.

Die separate Datei setzt `DEMO_MODE=true`, verwendet das Backend-Buildziel `local-demo` und das Volume `demo_data`. Die Vorgabe für `APP_ENV` ist `local-demo`. Bei einem Startfehler die Konfiguration überprüfen. Keine Schutzprüfungen für den Betrieb auf Servern umgehen. Der reguläre Start verlangt einen deaktivierten Demo-Modus.

## Regulärer Zugang auf Port 8080

Der reguläre Start erzeugt keine Benutzer. Zur Einrichtung von Konten mit selbst vergebenen Passwörtern im zweiten Terminal im Projektordner ausführen.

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

### Auftrag 006 · Demokunden und persönliche Abnahme

Für den gemeinsamen Test dieselbe lokale Instanz mit unterschiedlichen Konten nacheinander oder in getrennten Browserprofilen verwenden. Zwei getrennte Docker-Installationen haben jeweils eigene Daten. Auf Port 8081 gelten die Demo-Befehle oben. Für den regulären Betrieb auf Port 8080 bei Bedarf zuerst `demo-users` und dann den folgenden Befehl ausführen.

```powershell
docker compose exec backend flask --app app demo-customers
```

Der optionale Befehl erzeugt je zwei fiktive Akten für Artur und Marius. Der Administrator sieht alle vier über seine Rolle. Ein erneuter Aufruf erkennt die Akten an einem internen Schlüssel, auch nach Umbenennung oder Übertragung. Er überschreibt keine Eingaben. In einem bereits genutzten Volume können weitere Kunden vorhanden sein.

| Schritt | Durchführung | Erwartetes Ergebnis |
| --- | --- | --- |
| 1 | Artur und Marius melden sich jeweils an und notieren ihre Ausgangszahl. | Jeder sieht nur die eigenen aktiven Akten. |
| 2 | Artur öffnet „Kunden“ und „+ Neuer Kunde“, lässt zunächst den Nachnamen leer und legt dann „Nora Fiktiv“ mit PLZ 01234 an. | Pflichtfeldprüfung greift. Nach dem Speichern erscheint eine eindeutige Nummer. Kein Beraterfeld für Artur. Seine Zahl steigt um eins. |
| 3 | Artur sucht die Nummer, öffnet die Akte, ändert den Wohnort und speichert. | Nummer und führende Null bleiben erhalten. Die Änderung ist nach erneutem Öffnen sichtbar. |
| 4 | Artur bricht die Archivierung einmal ab, bestätigt sie danach und sucht mit „Archiviert“. Anschließend reaktiviert er die Akte. | Abbruch ändert nichts. Archivierung senkt die aktive Zahl um eins, Reaktivierung stellt sie wieder her. |
| 5 | Marius sucht diese Nummer vor dem Wechsel. | Kein Treffer, auch mit Status „Alle“. |
| 6 | Als Admin die Beraterfilter vergleichen. Eine neue fiktive Akte erst ohne und dann mit aktivem Berater anlegen. | Die Anlage erfordert einen aktiven Berater. Admin sieht beide Bestände. |
| 7 | Als Admin die Akte „Nora Fiktiv“ bearbeiten und die Übergabe von Artur an Marius bestätigen. | Artur findet die Nummer nach erneuter Suche nicht mehr. Marius kann sie aufrufen und bearbeiten. Die Summe beim Admin bleibt durch die Übergabe unverändert. |
| 8 | Beide prüfen die Kundenansicht auch bei schmalem Browserfenster und melden sich ab. | Alle Felder und Aktionen bleiben bedienbar. Nach der Abmeldung erscheint die Anmeldung. |

Je Person Datum, getesteten Stand, Ergebnis je Schritt und Abweichungen für das [Projekttagebuch](PROJEKTTAGEBUCH.md) festhalten. Keine Passwörter oder echten Kundendaten aufnehmen. Persönliche Ergebnisse erst nach tatsächlicher Prüfung eintragen.

### Sitzungen und Betrieb

Die sieben manuellen Abnahmeschritte für Auftrag 005 sind im [Projekttagebuch](PROJEKTTAGEBUCH.md) dokumentiert. Artur hat alle bestanden. Marius’ persönliche Abnahme steht aus.

- Die Anmeldung nutzt ein signiertes HttpOnly-Cookie mit SameSite=Lax und eine höchstens acht Stunden gültige Datenbanksitzung. Nach fünf Fehlversuchen pro Adresse des Kontos oder 30 pro Quell-IP innerhalb von 15 Minuten können weitere Anmeldungen zeitweise HTTP 429 erhalten. Bei gemeinsam genutzten Netzadressen kann dies mehrere Nutzer betreffen.
- Ohne `SECRET_KEY` erzeugt jeder Backend-Prozess einen zufälligen Schlüssel. Für den lokalen Betrieb mit einem Gunicorn-Worker reicht dies aus. Nach einem Neustart die Seite neu laden und erneut anmelden. Für mehrere Prozesse oder Azure einen gemeinsamen, dauerhaft verwalteten Zufallsschlüssel mit mindestens 32 zufälligen Bytes über die Laufzeitumgebung bereitstellen. Keine echten Schlüssel in Compose oder Git hinterlegen.
- Lokal läuft HTTP. Erst für HTTPS `COOKIE_SECURE=true` setzen. `TRUST_NGINX=true` gilt für das isolierte Compose-Backend, vor dem Nginx den Client-IP-Header überschreibt. Bei direktem Flask-Zugriff ausgeschaltet lassen. Für Azure die Proxy-Kette erneut prüfen.
- Beim Upgrade von Auftrag 004 ergänzt `init-db` die Tabellen `login_sessions` und `login_failures`. Die vier bestehenden Tabellen werden unverändert weiterverwendet. Das Volume beibehalten. Diese additive Änderung erfordert keine Spaltenänderung.
- Ab Auftrag 006 ergänzt `init-db` die fehlenden Kundenspalten, eindeutige Indizes und `advisor_changes`. Bestehende Kundennummern entstehen aus der bisherigen ID. Ohne dokumentierte Altänderung wird zunächst der Erstellungszeitpunkt als Änderungszeitpunkt verwendet. Für diese Implementierung SQLite mit Unterstützung für generierte Spalten verwenden. Das Docker-Image wurde damit geprüft.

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

## Erstgespräch starten und vorführen

1. Für einen Test nur das eigenständige Demo-Projekt aus dem Projektstamm starten.

   ```powershell
   docker compose -p finansea-local-demo -f docker-compose.demo.yml up --build -d --wait
   ```

2. [Lokale Demo](http://localhost:8081) neu laden, als Artur anmelden und unter **Kunden → Akte öffnen → Erstgespräch starten** eine aktive fiktive Akte wählen. Bei leerem Bestand eine Testakte anlegen. Keine echten Personen oder Gesundheitsdaten erfassen.
3. Über die Abschnitte springen oder mit „Weiter“ durch das Gespräch gehen. Auf „Gespeichert“ warten. „Pausieren“ führt zur Akte zurück. Dort setzt „Fortsetzen“ den Entwurf fort. „Gespräch abbrechen“ beendet ihn endgültig.
4. Bei Bedarf die Rechenwerte direkt im Rechner freigeben. Im Abschnitt „Abschluss“ alle Freigaben kontrollieren. Die Auswahl gilt für die Präsentation und nach Abschluss auch für nachfolgende Berater. Ohne Häkchen werden keine individuellen Ergebnisse gezeigt.
5. „Präsentieren“ öffnet die Kundenansicht. „Vollbild“ nutzt die Browserfunktion, bei Ablehnung eine kompakte Fensteransicht. Vor der Rückkehr zur internen Ansicht die Bildschirmfreigabe beenden. Am angemeldeten Gerät behält der Berater die Kontrolle.
6. Unterlagen, Frist und Folgetermin festhalten. Sind beide Termine gesetzt, muss der Folgetermin mindestens auf den nächsten Kalendertag fallen. Das System sendet keine Einladung. „Gespräch abschließen“ bestätigen und den schreibgeschützten Eintrag in der Akte öffnen.

Im regulären Betrieb nach einem Neubau mit Passwort anmelden. Beide Betriebsarten ergänzen beim Start die fehlende Tabelle über `init-db`. Das jeweilige Volume behalten. Bei Entwicklung ohne Docker den bestehenden Schritt `flask --app app init-db` erneut ausführen.

Artur bestätigte am 15.12.2026 alle 15 Prüfungen einschließlich nativem Vollbild im normalen Browser. Marius’ Abnahme steht aus.

[Persönliches Abnahmeprotokoll](ABNAHME-007.md) · [Rechenmodelle, Grenzen und Testbericht](ENTWICKLUNGSBERICHT.md)

## Kundenberatung und Beratungshistorie · 008

Nach dem Update die gewünschte Betriebsart neu bauen. Für die Abnahme ausschließlich das isolierte Demo-Projekt nutzen.

```powershell
docker compose -p finansea-local-demo -f docker-compose.demo.yml up --build -d --wait
```

1. [Demo auf Port 8081](http://localhost:8081) neu laden. Als Artur unter **Kunden → Akte öffnen** eine aktive fiktive Akte auswählen. Der Reiter „Stammdaten“ zeigt die Kontaktdaten. Das Erstgespräch bleibt auf der Übersicht erreichbar.
2. **Beratungshistorie → + Neue Beratung** öffnen. Art, Gesprächstag, Anlass und Startstatus auswählen. Das angemeldete Konto ist der ursprüngliche Autor. Ohne vorhandene Freigabe sind die Eingabefelder leer.
3. Übernommene Angaben prüfen. Nur fiktive Daten und keine Gesundheitsangaben in Freitexten eingeben. Folgeberatungen mit „Entwurf speichern“ oder „Als geplant speichern“ sichern. Anders als beim Erstgespräch gibt es hier keine automatische Speicherung.
4. Über „Fortsetzen“ weiterarbeiten. Empfehlungen beim Abschluss begründen. Freigabe für nachfolgende Berater bewusst wählen. Sie umfasst auch den Anlass und übernommene fachliche Angaben. „Abschließen“ oder „Gespräch abbrechen“ bestätigen. Beide Status sind endgültig.
5. Über die Hauptnavigation **Beratungshistorie** öffnen. Nach Name, Kundennummer, Berater oder Anlass suchen. Kunde, Art, Status und beide Datumsgrenzen lassen sich kombinieren. „Zurücksetzen“ zeigt alle zugänglichen Einträge. Die Aktenansicht ist stets auf einen Kunden begrenzt.
6. Über „Details“ einen Abschluss aufrufen und bei Bedarf einen Nachtrag festschreiben. Jeder Nachtrag hat eine eigene Freigabe. Ohne Häkchen sehen ihn nur sein Autor mit fortbestehendem Zugriff und die Administration. Auch abgeschlossene Erstgespräche können Nachträge erhalten. Dafür den Verlauf in der Akte verwenden.

Der Startbefehl ergänzt zwei Tabellen über `init-db`. Bei lokaler Entwicklung ohne Docker diesen Schritt erneut ausführen. Alte Volumes behalten. Der Dashboard-Wert zählt auch geplante und abgebrochene Gespräche sowie sichtbare Einträge archivierter Akten.

Artur hat 008 am 16.12.2026 mit 16/16 bestandenen Prüfungen abgenommen. Marius’ Abnahme steht aus. Die Versionskonfliktbehandlung ist technisch geprüft und von Artur nicht ausdrücklich persönlich bestätigt.

[Persönliches Prüfprotokoll 008](ABNAHME-008.md) · [Technische Übergabe](ENTWICKLUNGSBERICHT.md) · [Weitere Werkzeuge](ROADMAP.md)

## Versicherungsspiegel ausprobieren · 008.1

Im Projektstamm die lokale Demo auf dem Standardport neu bauen. Der integrierte Start ergänzt alle fehlenden Tabellen. Keine Volumes löschen.

```powershell
docker compose -p finansea-local-demo -f docker-compose.demo.yml up --build -d --wait
```

1. [Lokale Demo](http://127.0.0.1:8081) öffnen und Artur wählen. Eine neue fiktive Akte anlegen. Keine Gesundheitsdaten eingeben.
2. Unter **Versicherungsverträge** in einer leeren Demo-Akte **Demobeispiel laden** bestätigen. Die Schaltfläche speichert zwei Verträge und ein Konzept. Alternativ mit **+ Vertrag** und **+ Konzept** selbst beginnen.
3. **Kundenansicht** und **Vollbild** wählen. 27 € gegenüber 23 € pro Monat prüfen. Im Vergleich sind 48 € jährlich gespart und 25 € einmalige Kosten separat ausgewiesen.
4. Unter **Entwurf fortsetzen** Vorschläge ändern, begründen und vor dem Verlassen speichern. Die Live-Vorschau speichert keine Eingaben. Freigabe und Abschluss bewusst prüfen. Änderungen des tatsächlichen Bestands separat erfassen.
5. Über die Ansicht zwischen Bestand und Konzept wechseln und das passende PDF herunterladen. In einer Folgeberatung **Versicherungsspiegel öffnen** wählen.

Bei lokaler Entwicklung ohne Container die aktualisierten Backend-Abhängigkeiten installieren und `init-db` wie oben erneut ausführen. Für den optionalen Edge-Test zusätzlich Playwright in der Projektumgebung installieren. Der Test legt bei jedem Lauf eine neue fiktive Demo-Akte an.

```powershell
.\backend\.venv\Scripts\python.exe -m pip install playwright
.\backend\.venv\Scripts\python.exe frontend/tests/insurance_demo.py
```

Artur hat 008.1 am 16.12.2026 mit 18/18 Prüfungen abgenommen. Marius’ Abnahme steht aus.

[Abnahme 008.1](ABNAHME-008.1.md) · [Entwicklungsbericht von Artur](berichte/008.1/Artur.md)

## Gemeinsame Demo 008.4 und separater regulärer Start

[Persönliche Abnahme](ABNAHME-008.4.md) · 10/10 durch Artur. Bei einem Eintrag zeigt der Spiegel „1 Vertrag“, ab zwei „Verträge“. Fehlende Tarifangaben und Vertragsnummern hinterlassen keine leeren Trennzeichen.

PowerShell im Integrations-Worktree mit freien Ports 8082 und 8083. Die beiden Projekte besitzen getrennte Netzwerke und Volumes. Standardports ohne Variablen sind 8080 und 8081.

~~~powershell
$env:FRONTEND_PORT = "8082"
docker compose -p finansea-0084-reg -f docker-compose.yml up --build -d --wait
$env:DEMO_PORT = "8083"
docker compose -p finansea-0084-demo -f docker-compose.demo.yml up --build -d --wait
docker compose -p finansea-0084-demo -f docker-compose.demo.yml exec -T backend flask --app app demo-customers
~~~

[Regulärer Login](http://localhost:8082) · [Demo](http://localhost:8083) → Artur → Kunden → Paul Beispiel → Akte öffnen. Unter **Finanzanalyse** das Beispiel laden. Unter **Versicherungsverträge** das Demobeispiel in einer leeren Akte anlegen. Nur fiktive Daten verwenden. Das Laden des Versicherungsbeispiels speichert Verträge und Konzept sofort. Die Finanzanalyse speichert erst nach Klick auf Speichern.

Zum Beenden pro Projekt den passenden Befehl mit `stop` anstelle von `up --build -d --wait` ausführen, zum Fortsetzen mit `start`. Die Variablen gelten für die aktuelle PowerShell. Für Standardports eine neue Sitzung öffnen. [Prüfanleitung](berichte/008.4/Artur.md).

## 008.2c · Lokale Vorführung

PowerShell im Worktree von `feature/altersvorsorge-praesentation`, freie Ports 8093 und 8094 vorausgesetzt. Nur fiktive Daten im lokalen Demo-Projekt verwenden.

```powershell
$env:DEMO_PORT = '8093'
docker compose -p finansea-0082c-demo -f docker-compose.demo.yml up --build -d --wait
docker compose -p finansea-0082c-demo -f docker-compose.demo.yml exec -T backend flask --app app demo-customers
```

[Demo](http://127.0.0.1:8093) → Artur → Kunden → Paul Beispiel → Akte öffnen → Finanzanalyse. In der vorbereiteten Demo den Vergleich öffnen. Bei einem neuen Volume über „Beispiel laden“ starten. Für unterschiedliche Beiträge die Hinweise lesen und eine begründete Bestätigung erfassen oder die Beiträge angleichen. Im Ergebnis sind „Präsentieren“ und die PDF-Vorschau verfügbar. Vor der Ausgabe die Varianten und die optionalen Szenarien prüfen. Die Zusatzrenditen werden nicht gespeichert.

Separater regulärer Kontrollstart und Stoppen ohne Volumenverlust

```powershell
$env:FRONTEND_PORT = '8094'
docker compose -p finansea-0082c-reg -f docker-compose.yml up --build -d --wait
docker compose -p finansea-0082c-reg -f docker-compose.yml stop
docker compose -p finansea-0082c-demo -f docker-compose.demo.yml stop
```

In einer frischen Shell bleiben die Standardports 8080 und 8081 erhalten. [Bericht und Prüfungen](berichte/008.2c/Artur.md)

## 008.2d · Interaktiver Vergleich

Im Worktree von `feature/altersvorsorge-praesentation` in PowerShell starten. Für diese Vorführung sind ein eigener Projektname, ein leeres oder bereits zu dieser Demo gehörendes Volume und der freie lokale Port 8095 vorgesehen.

```powershell
$env:DEMO_PORT = '8095'
docker compose -p finansea-0082d-demo -f docker-compose.demo.yml up --build -d --wait
docker compose -p finansea-0082d-demo -f docker-compose.demo.yml exec -T backend flask --app app demo-customers
```

[Lokale Demo](http://127.0.0.1:8095/) → Artur → Kunden → Paul Beispiel → Akte öffnen → Finanzanalyse → Vertrag A · Vertrag B. Für den Fall C zahlt jeder Vertrag 100 € monatlich über 30 Jahre. Nur B hat 2 % Beta. Die Schnellwahl **6 % simulieren** berechnet D für die angezeigte Auswahl. **Kosten präsentieren** öffnet nach Freigabe den dritten Schritt. **Zurück zur Beratung** und **Zurücksetzen** führen zu C. Die Eingaben unter „Weitere Marktentwicklung“ sind zwei optionale Zusatzrechnungen, unabhängig von den Reglern.

Bei einem frischen Volume erzeugt der CLI-Befehl ausschließlich die fiktiven Akten. Um C erstmals anzulegen, in der Finanzanalyse „Beispiel laden“ wählen, im Sparverhalten B auf 100 € ändern, unter Kosten „Beta 2“ auf 2 setzen, Ergebnis prüfen und speichern. Die Projektdaten in 008.2c bleiben separat.

Nur diese Demo anhalten und später wieder starten, jeweils im selben Worktree.

```powershell
docker compose -p finansea-0082d-demo -f docker-compose.demo.yml stop
docker compose -p finansea-0082d-demo -f docker-compose.demo.yml start
```

[Prüfanleitung](ABNAHME-008.2d.md) · [Entwicklungsbericht](berichte/008.2d/Artur.md)

## 008.3 · Beratungsdokumentation

Im Worktree `feature/beratungsdokumentation` unter PowerShell mit freiem lokalem Port 8101 starten. Die Demo nutzt ein eigenes Volume.

```powershell
$env:DEMO_PORT = '8101'
docker compose -p finansea-0083-abnahme -f docker-compose.demo.yml up --build -d --wait
docker compose -p finansea-0083-abnahme -f docker-compose.demo.yml exec -T backend flask --app app demo-customers
```

[Lokale Demo](http://127.0.0.1:8101/) → Artur → Kunden → Nora Seewald → Akte öffnen → Beratungsdokumentation → Version 1 → PDF herunterladen. Version 2 ist ein eigener Entwurf. Die vorbereitete Akte liegt nur im lokalen Abnahme-Volume. Auf einer frischen Installation eine fiktive Akte auswählen, unter Beratungshistorie eine Beratung anlegen und unter Beratungsdokumentation „Neue Dokumentation“ wählen. Alternativ kann das im [Bericht](berichte/008.3/Artur.md) beschriebene Browser-Skript die Beispielakte anlegen.

Beim Schrittwechsel oder über „Entwurf speichern“ sichern. Vor dem Finalisieren im letzten Schritt die PDF-Vorschau öffnen und fehlende Angaben ergänzen. Ein erneuter Download liefert die ursprünglich erzeugte Datei. Unterschriften außerhalb der Anwendung platzieren. Die Beraterwelt nimmt keine unterschriebenen Dokumente entgegen.

Nur dieses Projekt anhalten, ohne Daten zu löschen

```powershell
docker compose -p finansea-0083-abnahme -f docker-compose.demo.yml stop
```

Zum Fortsetzen im selben Ordner `start` anstelle von `stop` verwenden. Der reguläre Start über `docker compose up --build` bleibt unverändert.
