# Entwicklungsstand und nächste Schritte

Stand 14.12.2026 · Auftrag 004 lokal auf Basis von `f3f7c37` · [Entwicklungsbericht](ENTWICKLUNGSBERICHT.md)

**Auftrag 004 ist akzeptiert.** Compose-Start, Browseranzeige und SQLite-Persistenz sind lokal geprüft. Nach Veröffentlichung den Start aus einem frischen Checkout bestätigen.

| Bereich | Vorhanden | Offen |
| --- | --- | --- |
| Backend und Datenbank | Flask, Status-API, vier Modelle, Fremdschlüssel, wiederholbares `init-db`, fünf Tests | Fachliche JSON-Endpunkte, Validierung und Verfahren für Schemaänderungen |
| Zugang | Nutzer mit Rolle, Aktivkennzeichen und Hash-Feld | Anmeldung, Abmeldung, Sitzungen, Kontoverwaltung und Rechteprüfung |
| Dashboard | Bootstrap-Oberfläche mit Live-Status | Alle drei Zahlen sind fest auf 0 gesetzt. Daten rollenbezogen abrufen und darstellen |
| Kunden | Modell mit Berater und Archivkennzeichen | API, Suche, Liste, Detailansicht und Formulare |
| Gespräche und Historie | Gemeinsames Modell für Erstgespräch und Beratung | Erfassung, Bearbeitung und Verlauf pro Kunde |
| Aufgaben | Modell mit Zuständigkeit und optionalem Kundenbezug | API und Oberfläche für Zuweisung, Fristen und Erledigung |
| Betrieb | Docker Compose, Gunicorn, Nginx, Volume und Healthchecks sowie lokaler Entwicklungsstart | Prüfung aus frischem Checkout nach Freigabe, Azure und Subdomain |

## Empfohlene Reihenfolge

1. **Rechte und Anmeldung umsetzen.** Rollenmatrix mit Artur und Marius festlegen. Erstes Konto ohne hinterlegtes Passwort einrichten. Login, Logout, aktuelle Sitzung, Kontoverwaltung und Schutz schreibender Anfragen testen. Inaktive Konten und unzulässige Zugriffe berücksichtigen.
2. **Kundenverwaltung durchgängig bauen.** API und React-Ansichten gemeinsam umsetzen. Mit zwei Beraterkonten prüfen, dass fremde Kunden auch über direkte API-Aufrufe geschützt sind.
3. **Gespräche und Historie ergänzen.** Regeln für Status, Zeitangaben und Beraterwechsel festlegen. Zwei Gespräche für einen fiktiven Kunden speichern und die Reihenfolge prüfen.
4. **Aufgaben und Kennzahlen verbinden.** Aufgaben mit und ohne Kunde testen. Dashboard nach Anlage, Archivierung und Erledigung auf korrekte Zählung prüfen.
5. **Abgabe und Onlinebetrieb vorbereiten.** Vollständigen Ablauf aus frischem Checkout testen und Startanleitung aktualisieren. Azure-Speicher, Konfiguration, HTTPS und Anbindung von `beraterwelt.finansea.de` planen. Änderungen an der produktiven Homepage bleiben außerhalb dieses Projekts.

## Begleitende Aufgaben

Das [Projekttagebuch](PROJEKTTAGEBUCH.md) nach jedem abgeschlossenen Auftrag gemäß [AGENTS.md](AGENTS.md) am Dateiende fortführen. Für die Ausarbeitung insbesondere technische Entscheidungen und nachgewiesene Beiträge auswerten.

- Die npm-Dateien im Hauptordner sind über `.gitignore` ausgeschlossen. Bereinigung erst nach Zustimmung, anschließend Frontend erneut prüfen.
- Automatisierte React-Tests ergänzen, insbesondere für Lade-, Erfolgs- und Fehlerzustände. Die Vite-Vorlage in `frontend/README.md` bei der nächsten Überarbeitung der Startanleitung berücksichtigen.
