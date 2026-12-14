# Entwicklungsstand und nächste Schritte

Stand 14.12.2026 · Auftrag 005 von Artur persönlich abgenommen (7/7). Marius’ persönliche Abnahme steht aus. · [Entwicklungsbericht](ENTWICKLUNGSBERICHT.md)

**Auftrag 004 ist akzeptiert.** Compose-Start, Browseranzeige und SQLite-Persistenz sind lokal geprüft. Der zusätzliche Start aus einem frischen GitHub-Klon mit separatem Port und Volume war erfolgreich.

| Bereich | Vorhanden | Offen |
| --- | --- | --- |
| Backend und Datenbank | Flask, Status- und Konto-API, sechs Tabellen, additive Initialisierung, 16 Backend-Tests | Fachliche JSON-Endpunkte und Migrationen bei künftigen Spaltenänderungen |
| Zugang | Anmeldung, Abmeldung, CSRF, Sitzungswiderruf, Rollenprüfung, Demo-CLI und Kontoverwaltung | Wiederherstellung des letzten Admin-Zugangs und HTTPS-Betrieb planen |
| Dashboard | Bootstrap-Oberfläche mit Live-Status | Alle drei Zahlen sind fest auf 0 gesetzt. Daten rollenbezogen abrufen und darstellen |
| Kunden | Modell mit Berater und Archivkennzeichen | API, Suche, Liste, Detailansicht und Formulare |
| Gespräche und Historie | Gemeinsames Modell für Erstgespräch und Beratung | Erfassung, Bearbeitung und Verlauf pro Kunde |
| Aufgaben | Modell mit Zuständigkeit und optionalem Kundenbezug | API und Oberfläche für Zuweisung, Fristen und Erledigung |
| Betrieb | Docker Compose, Gunicorn, Nginx, Volume und Healthchecks sowie lokaler Entwicklungsstart | Azure und Subdomain |

## Empfohlene Reihenfolge

1. **Abnahme ergänzen.** Marius’ Rückmeldung zu Auftrag 005 nach seiner persönlichen Prüfung im Tagebuch ergänzen.
2. **Kundenverwaltung durchgängig bauen.** API und React-Ansichten gemeinsam umsetzen. Mit zwei Beraterkonten prüfen, dass fremde Kunden auch über direkte API-Aufrufe geschützt sind.
3. **Gespräche und Historie ergänzen.** Regeln für Status, Zeitangaben und Beraterwechsel festlegen. Zwei Gespräche für einen fiktiven Kunden speichern und die Reihenfolge prüfen.
4. **Aufgaben und Kennzahlen verbinden.** Aufgaben mit und ohne Kunde testen. Dashboard nach Anlage, Archivierung und Erledigung auf korrekte Zählung prüfen.
5. **Abgabe und Onlinebetrieb vorbereiten.** Vollständigen Ablauf aus frischem Checkout testen und Startanleitung aktualisieren. Azure-Speicher, Konfiguration, HTTPS und Anbindung von `beraterwelt.finansea.de` planen. Änderungen an der produktiven Homepage bleiben außerhalb dieses Projekts.

## Begleitende Aufgaben

Das [Projekttagebuch](PROJEKTTAGEBUCH.md) nach jedem abgeschlossenen Auftrag gemäß [AGENTS.md](AGENTS.md) am Dateiende fortführen. Für die Ausarbeitung insbesondere technische Entscheidungen und nachgewiesene Beiträge auswerten.

- Die npm-Dateien im Hauptordner sind über `.gitignore` ausgeschlossen. Bereinigung erst nach Zustimmung, anschließend Frontend erneut prüfen.
- Die drei Frontend-Tests um automatisierte Browserabläufe ergänzen. Für Azure HTTPS, Schlüsselverwaltung, vertrauenswürdige Proxys und die Absicherung paralleler Admin-Änderungen bei Datenbankwechsel prüfen.
