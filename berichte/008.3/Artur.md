# 008.3 · Beratungsdokumentation für Berater

**29.12.2026 · Arturs Arbeitsbereich · Veröffentlichung vorbereitet**

## Ausgangspunkt

Der separate Worktree `feature/beratungsdokumentation` basiert auf `b33d8c6d8c258b7c4a2a97d8d8bd56f84f63d6be`. Diese Spitze von [PR #3](https://github.com/Artur-Finansea/Finansea-Beraterwelt-Uni/pull/3) enthält auch die Integration aus [PR #2](https://github.com/Artur-Finansea/Finansea-Beraterwelt-Uni/pull/2). Beide PRs waren beim Start offen und konfliktfrei. Main lag auf 02d28be. Es waren keine neuen veröffentlichten Entwicklungsstände von Marius erkennbar. Die fünf lokalen Nachträge zur Veröffentlichung von 008.2c/d bleiben im bisherigen Worktree und müssen vor späterer Zusammenführung abgeglichen werden. Für 008.3 kein Commit, Push, PR, Merge oder Deployment.

Ziel ist eine statische PDF zum Download durch den zuständigen Berater. Vorlage für die Gliederung war ein zweiseitiges Muster. Die tatsächliche Länge richtet sich nach dem Inhalt. Keine Übernahme von Originalpersonen, Kennungen, Unterschriften, Bildmaterial oder nicht belegten Abschnitten. Keine Kundenansicht oder Anbindung eines Signaturdienstes.

## Vom Gespräch zur Endfassung

1. Im Reiter der Kundenakte werden nur die für den Berater zugänglichen Dokumentversionen angezeigt. Der vierstufige Editor speichert per Schaltfläche und beim Schrittwechsel. Daten aus Kunden- und Beraterprofil werden in eine bearbeitbare Kopie übernommen. Da das vorhandene Profil weder Firma noch Vermittlerstatus enthält, ergänzt der Berater diese selbst. Beginn und Ende sind zu prüfen. Aus reinen Datumsangaben wird keine Uhrzeit abgeleitet.
2. Flask prüft für alle neun Routen unter `/api/customers/<int:cid>/documents` Sitzung, Beraterrolle und aktuelle Zuordnung. Administratoren sind ausgeschlossen. Die vorhandene CSRF-Prüfung gilt bei Schreibzugriffen einschließlich Vorschau. Die Größe des JSON-Objekts ist für dieses Modul auf 1 MiB begrenzt. Archivierte Akten sind schreibgeschützt. Unberechtigte Direktaufrufe geben keine Dokumentinhalte aus.
3. Die Quellauswahl beschränkt sich auf zulässige Gespräche dieser Akte, ausdrücklich freigegebene Ziele, Vertragsdaten ohne private Vermerke und eigene abgeschlossene, erfolgreich berechnete Vergleiche. 008.2 kennt keine dauerhafte Freigabe zur Weiterverwendung. Darum erteilt der Berater sie für einzelne Varianten je Dokument durch Auswahl. Der Server liest die Beträge mit Versionsbezug selbst. Bestehende Leistungsmerkmale können einzeln nach Prüfung gewählt werden. Kein automatischer Import von Gesprächsnotizen oder Gesundheitsfeldern. Freitext ist vor Freigabe inhaltlich zu prüfen.
4. Eine unvollständige Fassung darf gespeichert und als Entwurf angesehen werden. Feldbezogene Hinweise führen zurück zur Eingabe. Entscheidungen und Hinweise sind nicht vorgewählt. „Noch offen“ ist eine gültige Entscheidung. Bei Ablehnung sind Gründe erforderlich, bei abweichender Entscheidung zusätzlich die Abweichung. Weitere Varianten und ein Gespräch ohne konkrete Empfehlung sind möglich.
5. Die PDF-Vorschau wird mit derselben ReportLab-Funktion wie die Endfassung erzeugt. Die Kennzeichnung und der Erstellzeitpunkt unterscheiden sich. Die Bestätigung der Vorschau ist an Dokument, Revision, Akte und Nutzer gebunden und 30 Minuten gültig. Der Server prüft die Angaben erneut. Erst nach ausdrücklicher Bestätigung und erfolgreicher Erzeugung speichert er Endzeitpunkt, Freigabe und fertige PDF in einer Transaktion. Der Download liefert die unveränderten Daten aus der Datenbank.
6. Das neue Modell `advice_documents` speichert die Dokumentnummer, Version, Autor, Gesprächs- und Kundenbezug, den inhaltlichen Stand und die PDF als Binärdaten. Die Versionsspalte für konkurrierende Bearbeitung ist von der fachlichen Versionsnummer getrennt. Eine eindeutige Vorgängerreferenz verhindert doppelte Korrekturzweige. Eine Korrektur bleibt eine neue Version. Ein Nachfolger sieht nur ausdrücklich übergebene Endfassungen, keine fremden Entwürfe. Er kann die fremden Endfassungen herunterladen, jedoch keine Korrektur im Namen des Vorberaters anlegen.

Auszug aus `backend/documents.py` zur Trennung von Erzeugung und Speicherung

```python
content = render(doc, when)
# Nach erfolgreicher Prüfung der Endfassung
doc.finished, doc.shared, doc.pdf = when, g.data["shared"], content
db.session.commit()
```

## Prüfnachweise vom 29.12.2026

| Bereich | Ergebnis |
| --- | --- |
| Python | 159/159 Tests, darunter zehn neue Fälle. pip check lokal und in den Containern erfolgreich. |
| Frontend | 41/41 Tests, darunter vier neue. Lint ohne Warnung und Produktionsbuild erfolgreich. |
| Datenbank | 5/5 Initialisierungen und Migrationen aus leerer Datenbank, main, 008.1, 008.2a/b und b33d8c6. 18 Tabellen, 32 Fremdschlüssel, 52 API-Methoden/Pfade. Vom vorherigen 17-Tabellen-Stand blieben alle 19 Testzeilen erhalten. |
| Rechte und Fehler | Fremde Akte und fremde IDs, Administrator, fehlende Sitzung und CSRF, Archiv, Beraterwechsel, konkurrierende Revisionen, abweichende und offene Entscheidungen, Korrektur, Fehler beim Rendern sowie bytegleicher Download nach Kunden- oder Vertragsänderung geprüft. |
| Docker | Beide Compose-Dateien mit beiden Schreibweisen validiert. Isolierte Builds und Starts. Startseite und Status HTTP 200, Schnelllogin im regulären Projekt auf 8100 HTTP 404, in der Abnahmedemo auf 8101 HTTP 200. Temporäre Projekte auf 8099 und 8100 gestoppt. Keine Volumes gelöscht. |
| Edge | Vier Skripte erfolgreich. Versicherung, Integration und Vorsorge auf 8099. Auf 8101 Gespräch, Entwurf, Fortsetzen, leere Entscheidung, Sprung zum fehlenden Feld, Vorschau, Abschluss, PDF, Korrektur und ausgeblendeter Admin-Zugang. Desktop mit 1366 × 870, Mobilformat mit 390 × 844 Pixeln. |
| PDF | Vier Ausgaben mit insgesamt acht Seiten visuell und per Textextraktion geprüft. Einseitiger Entwurf, einseitige Endfassung ohne Empfehlung, zweiseitiges Browserbeispiel und vierseitiger Langfall mit mehreren Empfehlungen und drei Unterschriftsplätzen. Umlaute, Euro, Seitenzahlen und fehlender interner Testvermerk geprüft. Keine Formularfelder. SHA-256 der bereitgestellten Datei entspricht dem gespeicherten Stand von Version 1. |

**Probleme und Lösungen.** Die erste Deklaration für das verzögerte Laden der Binärspalte wurde von SQLAlchemy abgelehnt. Die ORM-Funktion `deferred` löst das Problem. Der Browserlauf traf zunächst die globale Historie und fand danach die Gesprächsauswahl nicht eindeutig. Der Test adressiert jetzt den Reiter der Akte und das konkrete Auswahlfeld. React-Hilfsfunktionen wurden wegen einer Lint-Warnung ausgelagert. Ein bedingter Seitenwechsel hält die Empfehlung im Beispiel mit der Entscheidung und dem Unterschriftsbereich auf Seite zwei. Beim langen Testtext musste der Prüfvergleich Zeilenumbrüche als Leerraum behandeln.

**Grenzen.** Das Werkzeug prüft Vollständigkeit und Berechtigungen. Es bewertet weder die fachliche Empfehlung noch die rechtliche Eignung des Dokuments. Ein externer Signaturtest, Papierausdruck und physisches Mobilgerät stehen nicht im technischen Nachweis. Die Freifläche ist auf Kunde, Berater und bis zu zwei zusätzliche Unterzeichnende ausgelegt. Bis zu sechs weitere Beteiligte, zehn Empfehlungen, zehn Vergleichsergebnisse und 40 Bestandsverträge je Dokument. Die Schreibsperre gilt innerhalb der Anwendung. Keine Aussage über Manipulationsschutz bei direktem Datenbankzugriff.

## Reproduktion und Hochschule

[Start und Stopp](../../README.md#0083--beratungsdokumentation) · [Persönliche Prüfung](../../ABNAHME-008.3.md). Die normalen Tests aus AGENTS.md mit vorhandener Python-Umgebung ausführen. Für die Migrationen zusätzlich `python -B backend/tests/integration_0084.py`. Für den Browserlauf Edge, Playwright und eine eigene lokale Demo mit DEMO_PORT verwenden. `python -B frontend/tests/documents_demo.py` legt eine fiktive Akte mit Endfassung und Korrekturentwurf an.

Für den Vortrag am 21.01.2027 kann Artur innerhalb seiner acht Minuten eine fehlende Kundenentscheidung zeigen, „Noch offen“ wählen, dann den Weg vom React-Editor über die Flask-Prüfung zur PDF und der gespeicherten Version erläutern. Als Gegenprobe lässt sich eine zweite Version öffnen und anschließend die erste Datei unverändert herunterladen. Für die Ausarbeitung die Entscheidung zur Speicherung der PDF mit dem Speicherbedarf und der Reproduzierbarkeit begründen. 5–10 Seiten je Person, Kapitel eindeutig zuordnen. Vollständige ZIP und Start mit `docker compose up --build` vor Abgabe am 28.02.2027 bis 23:59 Uhr aus frischer Entpackung prüfen.

**Beiträge und Quellen.** Artur stellte den Auftrag 008.3 und das Muster bereit. Codex analysierte den Code, implementierte das Modul, erzeugte die fiktiven Daten und führte technische Tests sowie Dokumentation durch. Quellen sind Auftrag, Musterstruktur, lokale Git- und GitHub-Abfragen, Testprotokolle sowie die kontrollierten Ausgaben. Für Marius ist in diesem Schritt kein eigener Beitrag belegt. Seine Bereiche 009/010 blieben unverändert. Zu diesem Zeitpunkt standen die persönlichen Prüfungen von Marius und Arturs Prüfungen für 008.2c und 008.3 noch aus. Artur übersprang 008.2d. Vor der persönlichen Prüfung waren es 92 bestätigte Schritte.

## 29.12.2026 · Persönliche Rückmeldung

Artur bestätigte im Chat die externe Platzierung beider Unterschriften auf der Musterdatei ohne Textüberdeckung. Die Aussage gilt für die geprüfte Kombination aus Datei und Werkzeug. Artur bestätigte 4/4 Einzelprüfungen in Schritt 1 und 6/6 in Schritt 2. Zu Schritt 3 gab er eine positive Gesamtrückmeldung ohne Einzelbestätigungen. Keine Verbesserungswünsche. Projektweit sind 92 + 4 + 6 = **102** manuelle Einzelprüfungen bestätigt. Marius’ persönliche Prüfungen stehen aus. Die vorläufige Zählung von 93 enthielt bereits den ersten Test. Quelle ist Arturs Rückmeldung zur Veröffentlichungsvorbereitung, siehe [Abnahmeprotokoll](../../ABNAHME-008.3.md).

## 29.12.2026 · Erneute technische Prüfung vor dem Commit

- 159/159 Backend-Tests und 41/41 Frontend-Tests bestanden. Lint, Produktionsbuild und Abhängigkeitsprüfung erfolgreich. Alle fünf Migrationsfälle erhielten die vorhandenen Testzeilen. Aus dem integrierten Stand blieben 19 von 19 erhalten. Das Ziel hat 18 Tabellen und 32 Fremdschlüssel. Die Prüfung erfasste 52 Kombinationen aus HTTP-Methode und Pfad.
- Beide Compose-Dateien mit beiden Befehlsvarianten validiert. Der erste Start scheiterte am ausgeschöpften Docker-Adresspool. Für die Wiederholung wurden freie Subnetze per zusätzlicher Compose-Eingabe nur zur Laufzeit vorgegeben. Die Projektdateien blieben unverändert. Auf diesem Rechner benötigt ein weiteres neues Compose-Projekt derzeit eine freie Netzzuweisung.
- Beide Builds und Starts erfolgreich. Auf 8102 (Demo) und 8103 (regulär) lieferten Startseite und Status HTTP 200, die Demo-Route jeweils 200 und 404. Beide Backend-Images bestanden `pip check` mit deaktiviertem pip-Cache. Vier Edge-Skripte für Dokumentation, Versicherung, Integration und Vorsorge bestanden. Keine erneute visuelle Prüfung sämtlicher PDF-Seiten.
- Nach dem Neustart des Demo-Backends entsprach die SHA-256-Prüfsumme der gespeicherten Version 1 weiterhin der heruntergeladenen PDF. Version 2 blieb Entwurf. Nur diese beiden Prüfprojekte wurden gestoppt. Die Abnahmedemo auf 8101 blieb aktiv.
- Die Prüfung der 25 vorgesehenen Textdateien ergab keine Hinweise auf echte Kundendaten, Zugangsdaten, lokale Datenbanken oder eingebettete Musterdateien. Der Wert `none` im Negativtest simuliert einen ungültigen Vorschaunachweis. Lokale PDFs, Screenshots und Testdaten bleiben außerhalb des Commits.

### Integration und Zusammenarbeit

GitHub zeigte fünf Branches und drei offene, technisch konfliktfreie PRs. #1 ist ein Entwurf, #2 zielt ebenfalls auf main, #3 auf den Integrationsbranch. Alle veröffentlichten Spitzen sind in der Basis von 008.3 enthalten. Kein neuer veröffentlichter Stand von Marius erkennbar. Solange #3 unverändert offen ist, isoliert ein späterer Vergleich gegen `feature/altersvorsorge-praesentation` die Änderungen von 008.3. Vor dem tatsächlichen PR erneut abgleichen.

Im vorherigen Worktree ergänzen drei der fünf lokalen Nachträge dieselben Stellen in Roadmap, Changelog und Tagebuch. Bei der späteren Integration beide Verläufe erhalten. Die zwei Einzelberichte bleiben ebenfalls dort. Mit Marius die Registrierung in `backend/app.py`, Zugriff in `backend/auth.py`, Migrationstests und den Reiter in `Customers.jsx` für 009/010 abstimmen.

Die Schnittstellenskizze in ZUSAMMENARBEIT.md sieht einen gesprächsbezogenen Pfad und den Abschlussstand vor. Die Implementierung verwaltet Versionen unter `/api/customers/<int:cid>/documents` mit Gesprächs-ID im Dokument. Eigene laufende oder geplante Gespräche können verknüpft werden. Abgebrochene Gespräche sind ausgeschlossen. Die Übernahme freigegebener Ziele setzt den Abschluss voraus. Vor der Integration Pfad und zulässige Gesprächsstände gemeinsam festlegen.
