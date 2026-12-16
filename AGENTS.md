# Entwicklungsregeln für die Finansea-Beraterwelt

Diese Regeln gelten für das gesamte Uni-Repository von Artur und Marius.

## Vor der Arbeit

- Ausschließlich im Uni-Projektordner arbeiten. Die produktive Finansea-Homepage, DNS und produktive Infrastruktur unverändert lassen.
- [Projektkonzept](PROJECT.md) und [Roadmap](ROADMAP.md) lesen. Mit `git status -sb`, `git diff`, `git diff --cached` und `git log -5 --oneline` den Ausgangsstand prüfen.
- Vor parallelen Änderungen mit `git ls-remote --heads origin` die veröffentlichten Branches vergleichen. Bei Abweichungen die betroffenen Änderungen prüfen. Bei unklarem Konflikt mit Marius abstimmen. Fehlenden Remote-Zugriff offen benennen.
- Änderungen von Marius und sonstige lokale Arbeit erhalten. Keine Dateien ohne Zustimmung löschen. Das gilt auch für versehentliche Installationen. Keine Commits oder Pushes ohne ausdrückliche Freigabe.
- Vor einem Commit nur die vorgesehenen Pfade vormerken. Den Git-Index mit `git diff --cached --name-status` und `git diff --cached` auf Geheimnisse, Datenbanken und lokale Entwicklungsdateien prüfen. Dateiliste und Commit-Nachricht zur Freigabe vorlegen. Ein Push benötigt eine eigene Zustimmung.

## Parallele Zusammenarbeit ab 16.12.2026

- [Zusammenarbeit](ZUSAMMENARBEIT.md) vor jedem Auftrag lesen. Artur verantwortet 008.1 Versicherungsspiegel, 008.2 Altersvorsorgevergleich und 008.3 PDF-Beratungsdokumentation. Marius verantwortet 009 Aufgabenverwaltung und 010 dynamisches Dashboard. Finales Design, Sicherheit, Gesamttests und Azure gemeinsam bearbeiten.
- `main` stabil halten. Je Auftrag einen eigenen Feature-Branch vom aktuellen `origin/main` verwenden. Vorhandene lokale und veröffentlichte Branches prüfen und fremde Arbeit erhalten. Zusammenführung nach `main` ausschließlich per Pull Request mit gegenseitiger Prüfung. Keine Force-Pushes.
- Änderungen an gemeinsamen Schnittstellen, Migrationen, Routen, Navigation und Kennzahlen vorab mit der anderen Person abstimmen. Bei fachlichen Konflikten anhalten und beide Beteiligten zur Entscheidung einbeziehen.
- Je Auftrag und Entwickler einen eigenen Bericht unter `berichte/<Auftrag>/<Vorname>.md` nach [Vorlage](berichte/VORLAGE.md) führen. Den Sammelbericht bis 008 als Archiv erhalten. Gemeinsame Änderungen an Roadmap, Changelog und Tagebuch vor dem Merge abgleichen. Die Tagebuchpflicht gilt zusätzlich.

## Entwickeln

- Verständliche, kleine Änderungen mit React, Bootstrap, HTML, Flask, SQLAlchemy und SQLite umsetzen. REST-Endpunkte unter `/api` liefern JSON. Abstraktionen nur bei erkennbarem Bedarf hinzufügen.
- Nur fiktive Kundendaten verwenden, auch in Tests, Beispielen und Screenshots. Keine Passwörter, Zugangsdaten, lokalen Datenbanken oder Geheimnisse in Git ablegen. Testpasswörter zur Laufzeit erzeugen.
- Den Schnelllogin ausschließlich über `docker-compose.demo.yml` im lokalen Projekt `finansea-local-demo` verwenden. Das Demo-Volume, die Demo-Images und der Demo-Port gehören nicht in die reguläre Bereitstellung oder nach Azure. Bei Änderungen an der Anmeldung beide Betriebsarten einschließlich der Ablehnung im Normalbetrieb prüfen.
- Passwörter nur als Hash speichern. Bei geschützten Anfragen Identität, aktives Konto, Rolle und Zugriff auf den konkreten Datensatz im Backend prüfen. Eingaben serverseitig validieren.
- npm-Befehle im Ordner `frontend` oder mit `--prefix frontend` ausführen. Für Python die vorhandene virtuelle Umgebung in `backend` nutzen.
- Den Abgabestart mit `docker-compose up --build` als Ziel berücksichtigen. Für Azure Konfiguration über Umgebungsvariablen und einen persistenten Datenpfad vorsehen. Keine lokalen Rechnerpfade oder Zugangsdaten fest einbauen.

## Verbindliches Projekttagebuch

Nach jedem abgeschlossenen Entwicklungsauftrag, auch bei reinen Analyse- und Dokumentationsaufträgen, einen neuen Eintrag **am Ende** von [PROJEKTTAGEBUCH.md](PROJEKTTAGEBUCH.md) anfügen. Vorher den bisherigen Stand lesen. Bestehende Einträge niemals überschreiben, kürzen oder umsortieren. Korrekturen und nachgereichte Nachweise ausschließlich als datierten Nachtrag mit Bezug auf den ursprünglichen Eintrag ergänzen.

Auf Deutsch, fachlich korrekt und für Wirtschaftsinformatik-Studierende verständlich schreiben. Jeder Eintrag enthält folgende Angaben.

1. Datum und Aufgabenstellung, einschließlich Auftragsnummer, sofern vergeben
2. Ausgangssituation und Zielsetzung
3. Implementierte Funktionen oder sonstige Arbeitsergebnisse
4. Technische Entscheidungen und ihre Begründung
5. Aufgetretene Probleme und Lösungswege
6. Relevante kurze Code- oder Konfigurationsausschnitte mit Dateibezug
7. Geänderte und neu erstellte Dateien
8. Tatsächliche Testergebnisse einschließlich Fehlern, Nachprüfungen und Grenzen
9. Nachvollziehbare Beiträge der Projektmitglieder mit Quellen
10. Eingesetzte KI-Werkzeuge und deren konkrete Aufgaben
11. Relevanz für die schriftliche Ausarbeitung und Präsentation
12. Offene Aufgaben

Quellen wie Commit, Projektbericht oder Auftragsverlauf nennen. Rückblicke als solche kennzeichnen. Fehlende Belege und nicht zutreffende Punkte ausdrücklich benennen. Keine Arbeitsschritte, Arbeitszeiten, Zuständigkeiten oder Testergebnisse erfinden. Frühere Prüfergebnisse klar von aktuellen Läufen trennen. Keine Geheimnisse oder personenbezogenen Kundendaten in Auszüge übernehmen.

## Prüfen und abschließen

Jede neue Funktion mit passenden Tests absichern. Bei geschützten Funktionen auch verweigerte Zugriffe und fremde Datensätze testen. Backend-Tests mit isolierter Testdatenbank ausführen. Im Projektstamm gelten unter PowerShell folgende Prüfungen.

```powershell
.\backend\.venv\Scripts\python.exe -m pytest backend\tests -q
npm.cmd test --prefix frontend
npm.cmd run lint --prefix frontend
npm.cmd run build --prefix frontend -- --emptyOutDir=false
```

Die Build-Option erhält vorhandene Dateien in `dist`. Bei Änderungen am Startablauf zusätzlich den Compose-Start und die Verbindung der Dienste prüfen, sobald die Konfiguration existiert.

Nach jeder abgeschlossenen Aufgabe [Roadmap](ROADMAP.md) und [Änderungsprotokoll](CHANGELOG.md) aktualisieren. Geänderte Anforderungen in [PROJECT.md](PROJECT.md) und neue Startschritte in [README.md](README.md) nachführen. Zum Schluss Git-Status und Änderungen einschließlich neuer Dateien kontrollieren. Testergebnisse, offene Punkte und nicht ausgeführte Prüfungen nennen.

## Erstgespräche ab Auftrag 007

- Nur fiktive Angaben und keine Gesundheitsdaten eingeben. Keine Beraterbilder, Kontaktdaten oder Präsentationsdateien in das Repository übernehmen.
- Bei neuen Feldern zuerst klären, wer sie sehen darf. Interne Informationen von der Präsentationsauswahl in `frontend/src/guideData.js` und der serverseitigen Freigabe in `backend/meetings.py` ausschließen. Rollenwechsel, Entwurf und Abschluss getrennt testen.
- Rechenparameter mit Primärquelle, Zeitraum und Annahmen im [Entwicklungsbericht](ENTWICKLUNGSBERICHT.md) belegen. Browser- und Servermodell gemeinsam testen. Bestehende Abschlüsse einschließlich ihrer Modellwerte unverändert erhalten.

## Beratungshistorie ab 008

- Für 008.1 bis 008.3 Kunden-ID und Gesprächs-ID wiederverwenden. Vor jeder Anzeige, Übernahme oder Ausgabe Berechtigung und Freigaben serverseitig prüfen. Interne Notizen und private Nachträge aus Freigaben, Suche und späteren Kundendokumenten ausschließen.
- Abschlüsse erhalten. Ergänzungen als eigene Nachträge mit tatsächlichem Autor, Zeitpunkt und Sichtbarkeit erfassen. Beim Test auch Fremdzugriff, Übergabe, parallele Bearbeitung sowie Altbestand aus 007 prüfen.
- Versicherungsspiegel, Altersvorsorgevergleich und PDF-Ausgabe sind separate Aufträge. Siehe [Roadmap](ROADMAP.md).
