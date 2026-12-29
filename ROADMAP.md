# Entwicklungsstand und nächste Schritte

## 29.12.2026 · 008.3 · Veröffentlichung vorbereitet

[Bericht](berichte/008.3/Artur.md) · [Persönliche Prüfung](ABNAHME-008.3.md). Grundlage ist der inzwischen auf GitHub veröffentlichte Stand b33d8c6 aus PR #3. Die weiter unten festgehaltene Veröffentlichungsvorbereitung ist historisch. Beratungsdokumentation, PDF und Korrekturversionen auf eigenem Branch lokal geprüft. 159 Backend-Tests, 41 Frontend-Tests, fünf Migrationen und vier Browserläufe bestanden. Artur bestätigte 4/4 Einzelprüfungen in Schritt 1 und 6/6 in Schritt 2. Zu Schritt 3 gab er eine positive Gesamtrückmeldung ohne Einzelbestätigungen. Keine Verbesserungswünsche. Projektweit sind 92 + 4 + 6 = **102** manuelle Einzelprüfungen bestätigt. Marius’ persönliche Prüfungen stehen aus. 008.2c bleibt offen, 008.2d wurde übersprungen.

Nächste Schritte für 008.3 sind die separate Commit-Freigabe und vor der Integration die Abstimmung des Dokumentpfads und der zulässigen Gesprächsstände mit Marius. Die fünf lokalen Nachträge aus 008.2c/d separat abgleichen, insbesondere die drei gemeinsamen Dokumente. Bei weiterhin offenem PR #3 dessen Branch als Vergleichsbasis verwenden. Noch keine Veröffentlichung.

## 29.12.2026 · Gemeinsame Veröffentlichung von 008.2c und 008.2d vorbereitet

Die [gemeinsame technische Prüfung](berichte/008.2d/Artur.md) ist abgeschlossen. Die frühere SVG-Warnung aus 008.2c wurde in 008.2d behoben. 008.4 ist auf dem Integrationsbranch veröffentlicht, [PR #2](https://github.com/Artur-Finansea/Finansea-Beraterwelt-Uni/pull/2) ist weiter offen. Den Vergleich gegen diesen Branch prüfen, solange die Integration auf main fehlt. Der lokale Branch `feature/altersvorsorge-praesentation` ist noch unveröffentlicht. Commit und Veröffentlichung warten auf Freigabe. 92 bestätigte Schritte, persönliche Prüfung von 008.2d übersprungen, 008.2c offen.

Für den Vortrag am 21.01.2027 sind acht Minuten pro Person vorgesehen. Die Ausarbeitung umfasst 5–10 Seiten je Person mit eindeutiger Autorenschaft je Kapitel. Vor Abgabe der vollständigen ZIP am 28.02.2027 bis 23:59 Uhr den Start nach Entpacken mit `docker compose up --build` prüfen.

## 29.12.2026 · 008.2d · Technisch geprüft, persönliche Abnahme übersprungen

[Bericht](berichte/008.2d/Artur.md) · 149 Backend- und 37 Frontend-Tests bestanden. Live-Simulation, Kostenwirkung, Präsentation und PDF auf dem uncommittierten 008.2c-Stand geprüft. Artur überspringt die [persönliche Prüfung von 008.2d](ABNAHME-008.2d.md). Die Prüfung von 008.2c und die Abnahmen von Marius bleiben offen. Weiterhin 92 bestätigte Schritte. Steuer-, Renten- und Tarifdatenbankfunktionen bleiben späteren Aufträgen vorbehalten. Keine Veröffentlichung.

## 28.12.2026 · 008.2c · Lokal umgesetzt

[Bericht](berichte/008.2c/Artur.md) · 140 Backend- und 33 Frontend-Tests bestanden. [Schrittweise Abnahme](ABNAHME-008.2c.md) offen. 92 bestätigte Schritte unverändert. PR #2 ist offen, keine Veröffentlichung von 008.2c.

Technische Nachprüfung bestanden. Vor Veröffentlichung die React-Warnung zu den SVG-Datenpunkten prüfen. Für die persönliche Abnahme steht der gespeicherte Vergleich A/B in Paul Beispiels Demo-Akte bereit.

## 28.12.2026 · 008.4 · Lokale Systemintegration

[Integrationsbericht](berichte/008.4/Artur.md) · Versicherungsspiegel und Finanzanalyse gemeinsam in der Kundenakte. 17 reguläre Tabellen, vier geprüfte Datenbankübergänge und zwei isolierte Compose-Projekte. Artur hat [008.4 mit 10/10 abgenommen](ABNAHME-008.4.md), insgesamt 92 Schritte. Schritt 12 von 008.2a/b ist nicht separat bestätigt. Vertragsanzahl und Trennzeichen korrigiert, 129 Backend- und 30 Frontend-Tests bestanden. Commit und Veröffentlichung stehen aus. Marius’ Abnahmen sind offen.

## 19.12.2026 · 008.2a im separaten Worktree

Artur hat die Modellvorgaben für den eigenständigen Rechenkern freigegeben. [Modell 008.2a-1](berichte/008.2a/Artur.md) lokal implementiert, [72 Kernprüfungen](berichte/008.2a/Referenzfaelle.md) bestanden. Auf der Basis von `origin/main` bestanden insgesamt 115 Backend- und 18 Frontend-Tests. Oberfläche, API und Datenhaltung folgten mit 008.2b. Die gemeinsame Prüfrunde ist im Eintrag vom 22.12. dokumentiert. 008.1 läuft unabhängig über PR #1. Vor einer späteren Integration die gemeinsamen Dokumentationsänderungen abgleichen.

## Historischer Stand vor 008.2

Stand 16.12.2026 · Artur hat 005 (7/7), 006 (10/10), 006.1 (5/5), [007 (15/15)](ABNAHME-007.md), [008 (16/16)](ABNAHME-008.md) und [008.1 (18/18)](ABNAHME-008.1.md) persönlich abgenommen. Insgesamt sind 71 manuelle Prüfungen bestanden. **Marius’ Abnahmen für alle sechs Aufträge stehen aus.** Bis [008](ENTWICKLUNGSBERICHT.md) bestanden 43 Backend- und 18 Frontend-Tests. Der [Feature-Stand 008.1](berichte/008.1/Artur.md) besteht 50 Backend- und 22 Frontend-Tests.

**Auftrag 004 ist akzeptiert.** Compose-Start, Browseranzeige und SQLite-Persistenz sind lokal geprüft. Der zusätzliche Start aus einem frischen GitHub-Klon mit separatem Port und Volume war erfolgreich.

| Bereich | Vorhanden | Offen |
| --- | --- | --- |
| Backend und Datenbank | Flask, Status-, Konto- und Kunden-API, zehn reguläre Tabellen aus 008, fünf für 008.1 und zwei für 008.2 | Migrationen bei künftigen Änderungen und Datenbankwechsel |
| Lokaler Schnelllogin | Drei Demo-Konten auf Port 8081, eigenes Volume mit zusätzlicher Zuordnungstabelle, Browser- und Negativtests | Abnahme von 006.1 durch Marius. Für Azure ausschließlich das reguläre Buildziel verwenden |
| Zugang | Anmeldung, Abmeldung, CSRF, Sitzungswiderruf, Rollenprüfung, Demo-CLI und Kontoverwaltung | Wiederherstellung des letzten Admin-Zugangs und HTTPS-Betrieb planen |
| Dashboard | Live-Status, aktive Kunden und alle sichtbaren Gespräche | Offene Aufgaben zählen |
| Kunden | Akte, Suche, Filter, Anlage, Bearbeitung, Archiv, Reaktivierung und protokollierter Beraterwechsel | Persönliche Abnahme durch Marius |
| Gespräche und Historie | Erstgespräch, sechs Beratungsarten, globaler und aktenbezogener Verlauf, Filter, Nachträge und Freigaben | Marius’ Abnahme von 008 und später synchronisierter zweiter Bildschirm |
| Aufgaben | Modell mit Zuständigkeit und optionalem Kundenbezug | API und Oberfläche für Zuweisung, Fristen und Erledigung |
| Betrieb | Docker Compose, Gunicorn, Nginx, Volume und Healthchecks sowie lokaler Entwicklungsstart | Azure und Subdomain |

## Parallele Entwicklung ab 16.12.2026

Artur hat 008.1 persönlich abgenommen. Artur verantwortet 008.1 bis 008.3, Marius parallel 009 und 010. Pro Auftrag einen Feature-Branch und je Person einen [Bericht](berichte/VORLAGE.md) führen. Gemeinsame Schnittstellen vorab abstimmen, fachliche Konflikte gemeinsam lösen und ausschließlich über geprüfte Pull Requests nach `main` integrieren. Keine Force-Pushes. Details und geplante API-Pfade stehen in der [Zusammenarbeit](ZUSAMMENARBEIT.md).

| Verantwortung | Aufträge | Nächste Abstimmung |
| --- | --- | --- |
| Artur | 008.1 Versicherungsspiegel, 008.2 Altersvorsorgevergleich, 008.3 Beratungsdokumentation mit PDF | Vertragsfelder, Zuordnung zur Akte und Freigaben |
| Marius | 009 Aufgabenverwaltung, danach 010 dynamisches Dashboard | Aufgabenrechte nach Übergabe, Status und Zählregeln |
| Gemeinsam | Finales Design, Sicherheit, Gesamttests und Azure | Migrationen, Routen und Navigation vor Integration prüfen |

## Bestätigte Beratungswerkzeuge · jeweils separat umzusetzen

| Auftrag | Ziel | Anknüpfungspunkt |
| --- | --- | --- |
| 008.1 | Versicherungsspiegel | Versicherungsverträge je Kundenakte und Bezug zur Bestandsaufnahme |
| 008.2 | Vergleichsrechner für Altersvorsorge nach funktionalem Vorbild von Honorarkonzept | Finanzanalyse mit freigegebenen Recheneingaben und getrennten Szenarien |
| 008.3 | Beratungsdokumentation mit PDF-Ausgabe | Gesprächs-ID, Abschlussstand, Freigaben und Nachträge |

008.1 und 008.2a/b stehen gemeinsam in PR #2 zur Prüfung. Offen bleiben [Abstimmung zu 009](berichte/008.1/Abstimmung-009.md), Review und Merge-Freigabe. 008.2c wird lokal geprüft. 008.3 steht aus.

## Empfohlene Reihenfolge

PR #2 gemeinsam prüfen. Die Veröffentlichung von 008.2c separat abstimmen.

1. **Marius’ Abnahmen nachholen.** 005 regulär prüfen und für 006 und 006.1 die [Prüfschritte](README.md) mit den drei Demo-Konten durchgehen. Ergebnisse je Auftrag im Tagebuch festhalten.
2. **007 durch Marius prüfen lassen.** [Abnahmeprotokoll](ABNAHME-007.md) um seine Ergebnisse ergänzen. Für spätere Gesprächsarten die vorläufige Regel bestätigen oder anpassen.
3. **008 durch Marius prüfen lassen.** Das Zwei-Fenster-Szenario ist technisch getestet, von Artur nicht ausdrücklich persönlich abgenommen. Marius prüft anschließend 008.1 anhand des Abnahmeplans.
4. **Aufgaben und Kennzahlen verbinden.** Aufgaben mit und ohne Kunde testen. Dashboard nach Anlage, Archivierung und Erledigung auf korrekte Zählung prüfen.
5. **Abgabe und Onlinebetrieb vorbereiten.** Vollständigen Ablauf aus frischem Checkout testen und Startanleitung aktualisieren. Azure-Speicher, Konfiguration, HTTPS und Anbindung von `beraterwelt.finansea.de` planen. Änderungen an der produktiven Homepage bleiben außerhalb dieses Projekts.

## Begleitende Aufgaben

Das [Projekttagebuch](PROJEKTTAGEBUCH.md) nach jedem abgeschlossenen Auftrag gemäß [AGENTS.md](AGENTS.md) am Dateiende fortführen. Für die Ausarbeitung insbesondere technische Entscheidungen und nachgewiesene Beiträge auswerten.

- Die npm-Dateien im Hauptordner sind über `.gitignore` ausgeschlossen. Bereinigung erst nach Zustimmung, anschließend Frontend erneut prüfen.
- Weitere automatisierte Browserabläufe nach dem Beispiel von 008.1 ergänzen. Für Azure HTTPS, Schlüsselverwaltung, vertrauenswürdige Proxys und die Absicherung paralleler Admin-Änderungen bei Datenbankwechsel prüfen. Die SQLite-spezifische Nummernbildung und Suchfunktion bei einem Datenbankwechsel ersetzen.

## 22.12.2026 · 008.2b lokal umgesetzt

Variante C integriert 008.2a in die Finanzanalyse. [Technische Prüfung](berichte/008.2b/Artur.md) erfolgreich. Artur beendete die gemeinsame Prüfrunde mit positiver Gesamtrückmeldung. Schritte 1 bis 11 und die Jahresangaben wurden einzeln bestätigt. Für Schritt 12 liegt keine gesonderte Durchführungsbestätigung vor. Nächste Schritte sind Review, gemeinsame Abstimmung der Konzeptversion mit 008.1 und separat 008.2c für Diagramme und PDF. Der Feature-Commit wurde inzwischen separat veröffentlicht.

22.12.2026 · 008.2b · Prüfrunde beendet. Die persönliche Abnahme durch Marius bleibt offen.
