# Entwicklungsstand und nächste Schritte

Stand 15.12.2026 · Artur hat 005 (7/7), 006 (10/10) sowie 006.1 (5/5) und [007 (15/15)](ABNAHME-007.md) persönlich abgenommen. **Marius’ persönliche Abnahmen für alle vier Aufträge stehen aus.** 39 Backend- und 13 Frontend-Tests bestanden. · [Entwicklungsbericht](ENTWICKLUNGSBERICHT.md)

**Auftrag 004 ist akzeptiert.** Compose-Start, Browseranzeige und SQLite-Persistenz sind lokal geprüft. Der zusätzliche Start aus einem frischen GitHub-Klon mit separatem Port und Volume war erfolgreich.

| Bereich | Vorhanden | Offen |
| --- | --- | --- |
| Backend und Datenbank | Flask, Status-, Konto- und Kunden-API, acht reguläre Tabellen inklusive first_meetings, additive Migration, 39 Backend-Tests | Migrationen bei künftigen Änderungen und Datenbankwechsel |
| Lokaler Schnelllogin | Drei Demo-Konten auf Port 8081, eigenes Volume mit zusätzlicher Zuordnungstabelle, Browser- und Negativtests | Abnahme von 006.1 durch Marius. Für Azure ausschließlich das reguläre Buildziel verwenden |
| Zugang | Anmeldung, Abmeldung, CSRF, Sitzungswiderruf, Rollenprüfung, Demo-CLI und Kontoverwaltung | Wiederherstellung des letzten Admin-Zugangs und HTTPS-Betrieb planen |
| Dashboard | Live-Status und aktive Kunden je Zugriffsrecht | Beratungen und offene Aufgaben zählen |
| Kunden | Akte, Suche, Filter, Anlage, Bearbeitung, Archiv, Reaktivierung und protokollierter Beraterwechsel | Persönliche Abnahme durch Marius |
| Gespräche und Historie | Erstgespräche in der Akte mit Entwurf, Freigaben, Präsentation, Rechnern und Abschluss | Folgeberatung, vollständige Historie und synchronisierter zweiter Bildschirm |
| Aufgaben | Modell mit Zuständigkeit und optionalem Kundenbezug | API und Oberfläche für Zuweisung, Fristen und Erledigung |
| Betrieb | Docker Compose, Gunicorn, Nginx, Volume und Healthchecks sowie lokaler Entwicklungsstart | Azure und Subdomain |

## Empfohlene Reihenfolge

1. **Marius’ Abnahmen nachholen.** 005 regulär prüfen und für 006 und 006.1 die [Prüfschritte](README.md) mit den drei Demo-Konten durchgehen. Ergebnisse je Auftrag im Tagebuch festhalten.
2. **007 durch Marius prüfen lassen.** [Abnahmeprotokoll](ABNAHME-007.md) um seine Ergebnisse ergänzen. Für spätere Gesprächsarten die vorläufige Regel bestätigen oder anpassen.
3. **Gespräche und Historie ergänzen.** Regeln für Status, Zeitangaben und Beraterwechsel festlegen. Zwei Gespräche für einen fiktiven Kunden speichern und die Reihenfolge prüfen.
4. **Aufgaben und Kennzahlen verbinden.** Aufgaben mit und ohne Kunde testen. Dashboard nach Anlage, Archivierung und Erledigung auf korrekte Zählung prüfen.
5. **Abgabe und Onlinebetrieb vorbereiten.** Vollständigen Ablauf aus frischem Checkout testen und Startanleitung aktualisieren. Azure-Speicher, Konfiguration, HTTPS und Anbindung von `beraterwelt.finansea.de` planen. Änderungen an der produktiven Homepage bleiben außerhalb dieses Projekts.

## Begleitende Aufgaben

Das [Projekttagebuch](PROJEKTTAGEBUCH.md) nach jedem abgeschlossenen Auftrag gemäß [AGENTS.md](AGENTS.md) am Dateiende fortführen. Für die Ausarbeitung insbesondere technische Entscheidungen und nachgewiesene Beiträge auswerten.

- Die npm-Dateien im Hauptordner sind über `.gitignore` ausgeschlossen. Bereinigung erst nach Zustimmung, anschließend Frontend erneut prüfen.
- Die 13 Frontend-Tests um automatisierte Browserabläufe ergänzen. Für Azure HTTPS, Schlüsselverwaltung, vertrauenswürdige Proxys und die Absicherung paralleler Admin-Änderungen bei Datenbankwechsel prüfen. Die SQLite-spezifische Nummernbildung und Suchfunktion bei einem Datenbankwechsel ersetzen.
