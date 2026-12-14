# Entwicklungsstand und nächste Schritte

Stand 14.12.2026 · Auftrag 005 von Artur persönlich abgenommen (7/7) und als `022361c` veröffentlicht. Marius’ persönliche Abnahme steht aus. Auftrag 006 und 006.1 sind umgesetzt. 43 von 43 Tests bestanden. **Die persönliche Abnahme von Auftrag 006 durch Artur und Marius steht aus.** · [Entwicklungsbericht](ENTWICKLUNGSBERICHT.md)

**Auftrag 004 ist akzeptiert.** Compose-Start, Browseranzeige und SQLite-Persistenz sind lokal geprüft. Der zusätzliche Start aus einem frischen GitHub-Klon mit separatem Port und Volume war erfolgreich.

| Bereich | Vorhanden | Offen |
| --- | --- | --- |
| Backend und Datenbank | Flask, Status-, Konto- und Kunden-API, sieben reguläre Tabellen, additive Migration, 35 Backend-Tests | Migrationen bei künftigen Änderungen und Datenbankwechsel |
| Lokaler Schnelllogin | Drei Demo-Konten auf Port 8081, eigenes Volume mit zusätzlicher Zuordnungstabelle, Browser- und Negativtests | Persönliche Abnahme von 006.1. Für Azure ausschließlich das reguläre Buildziel verwenden |
| Zugang | Anmeldung, Abmeldung, CSRF, Sitzungswiderruf, Rollenprüfung, Demo-CLI und Kontoverwaltung | Wiederherstellung des letzten Admin-Zugangs und HTTPS-Betrieb planen |
| Dashboard | Live-Status und aktive Kunden je Zugriffsrecht | Beratungen und offene Aufgaben zählen |
| Kunden | Akte, Suche, Filter, Anlage, Bearbeitung, Archiv, Reaktivierung und protokollierter Beraterwechsel | Persönliche Abnahme durch Artur und Marius |
| Gespräche und Historie | Gemeinsames Modell für Erstgespräch und Beratung | Erfassung, Bearbeitung und Verlauf pro Kunde |
| Aufgaben | Modell mit Zuständigkeit und optionalem Kundenbezug | API und Oberfläche für Zuweisung, Fristen und Erledigung |
| Betrieb | Docker Compose, Gunicorn, Nginx, Volume und Healthchecks sowie lokaler Entwicklungsstart | Azure und Subdomain |

## Empfohlene Reihenfolge

1. **Beim nächsten Termin mit Auftrag 006 beginnen.** In der [lokalen Demo](http://localhost:8081) die [Prüfschritte](README.md) mit allen drei Konten durchführen. Eine fiktive Akte anlegen, bearbeiten, archivieren, reaktivieren und als Admin übergeben. Vor und nach der Übergabe Sichtbarkeit und Kundenzähler für beide Berater vergleichen.
2. **Abnahmen festhalten.** Ergebnisse je Person für 006 und den Schnelllogin 006.1 im Tagebuch nachtragen. Marius’ Rückmeldung zu 005 ergänzen, sobald sie vorliegt.
3. **Gespräche und Historie ergänzen.** Regeln für Status, Zeitangaben und Beraterwechsel festlegen. Zwei Gespräche für einen fiktiven Kunden speichern und die Reihenfolge prüfen.
4. **Aufgaben und Kennzahlen verbinden.** Aufgaben mit und ohne Kunde testen. Dashboard nach Anlage, Archivierung und Erledigung auf korrekte Zählung prüfen.
5. **Abgabe und Onlinebetrieb vorbereiten.** Vollständigen Ablauf aus frischem Checkout testen und Startanleitung aktualisieren. Azure-Speicher, Konfiguration, HTTPS und Anbindung von `beraterwelt.finansea.de` planen. Änderungen an der produktiven Homepage bleiben außerhalb dieses Projekts.

## Begleitende Aufgaben

Das [Projekttagebuch](PROJEKTTAGEBUCH.md) nach jedem abgeschlossenen Auftrag gemäß [AGENTS.md](AGENTS.md) am Dateiende fortführen. Für die Ausarbeitung insbesondere technische Entscheidungen und nachgewiesene Beiträge auswerten.

- Die npm-Dateien im Hauptordner sind über `.gitignore` ausgeschlossen. Bereinigung erst nach Zustimmung, anschließend Frontend erneut prüfen.
- Die acht Frontend-Tests um automatisierte Browserabläufe ergänzen. Für Azure HTTPS, Schlüsselverwaltung, vertrauenswürdige Proxys und die Absicherung paralleler Admin-Änderungen bei Datenbankwechsel prüfen. Die SQLite-spezifische Nummernbildung und Suchfunktion bei einem Datenbankwechsel ersetzen.
