# Parallele Entwicklung ab 16.12.2026

008.4 ist lokal zusammengeführt und von Artur [persönlich abgenommen](ABNAHME-008.4.md). Marius’ Abnahmen sind offen. [Übergabe für Marius](berichte/008.4/UEBERGABE-MARIUS.md) vor 009 und 010 beachten. Die [Roadmap](ROADMAP.md) zeigt den Stand, [AGENTS.md](AGENTS.md) enthält die verbindlichen Regeln.

| Auftrag | Verantwortung | Feature-Branch | Bericht im jeweiligen Branch |
| --- | --- | --- | --- |
| 008.1 Versicherungsspiegel | Artur | `feature/versicherungsspiegel` | `berichte/008.1/Artur.md` |
| 008.2 Altersvorsorgevergleich | Artur | `feature/altersvorsorge-rechenkern` | `berichte/008.2a/Artur.md` und `berichte/008.2b/Artur.md` |
| 008.3 Beratungsdokumentation mit PDF | Artur | `feature/beratungsdokumentation` | `berichte/008.3/Artur.md` |
| 009 Aufgabenverwaltung | Marius | `feature/aufgabenverwaltung` | `berichte/009/Marius.md` |
| 010 Dynamisches Dashboard | Marius | `feature/dashboard` | `berichte/010/Marius.md` |

Die Branch-Namen für 008.3, 009 und 010 sind Vorschläge. Vorhandene Branches zuerst vergleichen. Finales Design, Sicherheit, Gesamttests und Azure bearbeiten beide gemeinsam, jeweils mit eigenem Bericht pro Person und einem Branch pro Auftrag.

## Vom Auftrag zum Pull Request

1. Im Projektstamm `git status -sb`, `git fetch origin` und `git branch -avv` prüfen. Bei lokaler Arbeit erst deren Verbleib klären. Bei einem vorhandenen Branch Autor und Stand prüfen. Nur für einen neuen Auftrag aus dem aktuellen gemeinsamen Stand starten, etwa mit `git switch --no-track -c feature/aufgabenverwaltung origin/main`. Einen nur auf GitHub vorhandenen eigenen Branch lokal einmalig mit `git switch --track origin/feature/versicherungsspiegel` übernehmen.
2. Gemeinsame Änderungen vorab im Auftrag oder Entwurf des Pull Requests festhalten. Beide klären betroffene Dateien, Datenfelder, Zugriffsrechte, Fehlerfälle, Tests und Reihenfolge der Zusammenführung. Den vereinbarten Stand im eigenen Bericht festhalten.
3. Fachlogik in eigenen Dateien entwickeln. Vor dem Review `git fetch origin` ausführen und `git diff --stat origin/main...HEAD` prüfen. Neue Änderungen aus `origin/main` im eigenen Feature-Branch per Merge integrieren. Bei fachlichem Konflikt anhalten, beide Varianten beschreiben und gemeinsam entscheiden. Keine fremden Branches verändern und keine Historie umschreiben.
4. Die Prüfungen aus AGENTS.md auf dem integrierten Stand ausführen. Im Pull Request Ziel, Schnittstellen, Migration, Nachweise, Grenzen und Bericht verlinken. Nach Freigabe den eigenen Branch mit `git push -u origin HEAD` veröffentlichen. Die andere Person prüft die Änderungen. Nur über einen Pull Request nach `main` zusammenführen. Keine Force-Pushes. Die direkte Veröffentlichung der Organisationsdokumente ist einmalig freigegeben.

## Schnittstellen und offene Entscheidungen

**Bestehender Stand aus 008.** `customers.id` identifiziert die Akte, `consultations.id` das Gespräch. `GET /api/history` liefert sichtbare Gespräche in `rows`. `GET /api/customers/{cid}/history/{mid}` prüft die Zuordnung zur Akte. Das Dashboard in `frontend/src/App.jsx` nutzt `active` aus `GET /api/customers/count` und `rows.length` aus der Historie. Aktive Kunden und sichtbare Gespräche haben unterschiedliche Zählregeln.

**Vorschlag zur gemeinsamen Abstimmung vor Umsetzung.** Die folgenden API-Pfade und Felder sind geplant. Kein Modul darf ihre Verfügbarkeit auf `main` voraussetzen.

| Modul | Übergabe und Grenze |
| --- | --- |
| 008.1 | `/api/customers/{cid}/contracts` liefert Verträge der Akte mit eigener Vertrags-ID. Optionalen Gesprächsbezug auf dieselbe Akte prüfen. Eine Übernahme in 008.2 über freigegebene Versions-IDs ist noch abzustimmen. |
| 008.2 | `/api/customers/{cid}/scenarios` hält Eingaben, Modellversion und Ergebnisse je Szenario getrennt. Nur freigegebene Werte übernehmen. Historische Abschlüsse unverändert lassen. |
| 008.3 | `/api/customers/{cid}/history/{mid}/document` verwendet den Abschlussstand und ausdrücklich erlaubte Nachträge. Vor Ausgabe Rechte erneut prüfen. Eine Freigabe für die Präsentation allein genügt für PDF nicht. |
| 009 | `/api/tasks` für Liste und Anlage, `/api/tasks/{id}` für Einzelaufgaben. Bestehendes Modell `Task` mit `title`, `due_date`, `priority`, `status`, `assigned_to` und optionaler `customer_id` nutzen. `created_by` aus der Sitzung ableiten. Artur übergibt aus der Kundenakte nur die Kunden-ID als Kontext. Marius verantwortet Formular und Speicherung. |
| 010 | `GET /api/dashboard` könnte `active_customers`, `visible_consultations` und `open_tasks` bündeln. Dieselben serverseitigen Filter wie in den jeweiligen Listen verwenden. Klick auf eine Kennzahl öffnet die entsprechend gefilterte Liste. Keine vertraulichen Detailtexte übertragen. |

**Vor 009 und 010 klären.** Welche Status zählen als offen? Was dürfen Ersteller, zuständige Person und Admin sehen und ändern? Die Zuordnung einer Aufgabe bleibt bei Beraterwechsel bestehen. Sie erteilt kein Recht auf die Kundenakte. Sichtbarkeit von Aufgabe, Beschreibung und Kennzahl nach Wechsel oder Archivierung gemeinsam entscheiden. Mit eigenen, fremden und kundenlosen Aufgaben prüfen, dass Liste und Zahl übereinstimmen. Bis 009 integriert ist, den bisherigen Platzhalter erhalten.

Alle Module verwenden `frontend/src/api.js` einschließlich CSRF-Schutz. Flask prüft aktive Sitzung, Rolle, Objektzugriff und Freigabe auch bei direkten Anfragen. Interne Notizen und private Nachträge bleiben aus Übergaben, Suche, Kennzahlen und Kundendokumenten ausgeschlossen.

## Wo Änderungen zusammentreffen

| Stelle | Konflikt und Gegenmaßnahme |
| --- | --- |
| SQLite und `backend/app.py` | Parallele Schemaänderungen können einzeln funktionieren und zusammen scheitern. Tabellen, Spalten und Reihenfolge vorab benennen. `create_all()` ergänzt keine Spalten vorhandener Tabellen. Additive, wiederholbare Schritte an leerer Datenbank und isoliertem 008-Testbestand prüfen. Nach Integration erneut starten und alte IDs, Beziehungen und Inhalte vergleichen. |
| Flask und Docker | Getrennte Blueprints mit eindeutigen Methoden und Pfaden verwenden. Registrierung, Modellimporte, `backend/Dockerfile` mit explizitem `COPY` und `backend/.dockerignore` gemeinsam prüfen. Erwartete Tabellen in den Datenbanktests abgleichen. Beide Betriebsarten getrennt testen. |
| Navigation und Kundenakte | `frontend/src/App.jsx` enthält Menü und Seitenwechsel. In `frontend/src/Customers.jsx` integriert Artur Verträge, Analyse und Dokumentation, Marius Aufgaben. Nur den eigenen Bereich ändern. Eigene Komponenten und begrenzte CSS-Regeln verwenden. Rückkehr zur richtigen Akte und Rollenansicht prüfen. |
| Dashboard | Marius koordiniert Änderungen der Kennzahlen und Navigation in 010. Artur stimmt zusätzliche Verweise vorher ab. Nach Anlage, Abschluss, Archivierung und Beraterwechsel mit den Listen vergleichen. |
| Gemeinsame Dokumente | Je Auftrag und Person die [Vorlage](berichte/VORLAGE.md) kopieren. Der [Sammelbericht](ENTWICKLUNGSBERICHT.md) bleibt Archiv bis 008. Roadmap und Changelog knapp halten. Tagebuch nur am Ende ergänzen. Bei konkurrierenden Nachträgen beide vollständig erhalten und Reihenfolge abstimmen. |
