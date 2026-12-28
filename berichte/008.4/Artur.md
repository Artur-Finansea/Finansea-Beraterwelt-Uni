# 008.4 · Gemeinsame Systemintegration | Arturs Arbeitsbereich

**28.12.2026 · Von Artur persönlich abgenommen.** [10/10 bestanden](../../ABNAHME-008.4.md), insgesamt 92 bestätigte Schritte. Die erste technische Prüfung und die spätere Nachprüfung sind getrennt dokumentiert. Kein abschließender Commit, Push, PR-Eingriff oder Deployment.

## Ausgangslage und Nachweis

Am 22.12. begann die Vorbereitung. Bei der Fortsetzung am 28.12. wurden die GitHub-Referenzen erneut geprüft. Die Abfrage der veröffentlichten Branches und PR-Köpfe zeigte diese drei Branches und PR #1 auf dem Versicherungsstand. Keine weiteren sichtbaren Entwicklungsbranches. Daraus lässt sich keine Aussage über lokale Arbeiten von Marius ableiten.

| Referenz | Git-Objekt |
| --- | --- |
| main | `02d28be3b97e5cb9442dff96eee167298260feaf` |
| feature/versicherungsspiegel und PR #1 | `e679c50d545593d4185569d67f9672897cb00799` |
| feature/altersvorsorge-rechenkern | `82b35e89950963133197eef544c90bd6cd45568d` |

Die beiden alten Arbeitsverzeichnisse enthalten jeweils sieben lokale Dokumentations- und Planungsdateien. Externe Sicherung in `Finansea-Backup-0084-20261222-1307`, erneuter SHA-256-Abgleich von Original und Kopie gegen das Manifest für alle 14 erfolgreich. Nur veröffentlichte Feature-Stände als Codebasis verwendet. Lokale Vorarbeiten bleiben separat erhalten. Die gemeinsame Dokumentation fasst den aktuellen Stand zusammen.

Der Worktree `integration/beraterwelt-008` wurde von origin/main angelegt. Fast-Forward auf 008.1, dort sieben Versicherungstests bestanden. Danach `git merge --no-ff --no-commit 82b35e8`. HEAD bleibt e679c50, MERGE_HEAD bleibt 82b35e8. Die zusammengeführte Fassung liegt im Index. Ein weiterer Checkout von HEAD allein enthält sie noch nicht. Bis zur Freigabe den Worktree und den laufenden Merge erhalten.

## 16 Konfliktblöcke in zehn Dateien

| Datei | Blöcke | Ursache und Entscheidung |
| --- | ---: | --- |
| backend/app.py | 2 | Beide Features ergänzten die Imports für Paket- und Direktstart. In beiden Pfaden Versicherung und Szenarien einbinden. Beide Registrierungen und Modellgruppen erhalten. |
| backend/Dockerfile | 1 | Konkurrierende COPY-Listen. Gemeinsame Dateien einmal, zusätzlich die drei Versicherungsmodule, scenarios.py und das Paket retirement ins Basisimage kopieren. |
| backend/tests/test_auth.py | 1 | Nach dem Vier-Tabellen-Upgrade erwarteten die Branches unterschiedliche Mengen. Beide Erweiterungen ausdrücklich prüfen, Altlogin erhalten. |
| backend/tests/test_database.py | 1 | Bei leerer Datenbank die vollständige Menge von 17 Tabellen verlangen. Fremdschlüsselprüfung erhalten. |
| frontend/src/Customers.jsx | 3 | Beide Komponenten importieren. Kennzeichnung im Register und Platzhalter im Inhalt verwenden dieselbe Namensmenge. So bleibt kein echtes Werkzeug als geplant markiert. |
| CHANGELOG.md | 1 | Beide historischen Änderungsfolgen mit ihren damaligen Testzahlen erhalten und Integrationsstand ergänzen. |
| PROJECT.md | 1 | Widersprüchliche Aussagen über den jeweils anderen Funktionsumfang durch gemeinsame Akte und getrennte Freigaben ersetzen. |
| PROJEKTTAGEBUCH.md | 1 | Gemeinsamen Anfang einmal übernehmen. Beide veröffentlichten Folgen vollständig erhalten. Zeilenvergleich gegen beide Eltern zeigte ausschließlich Einfügungen. |
| README.md | 1 | Anleitung für Bestand und Finanzanalyse erhalten. Gemeinsame Vorführung auf 8083 statt Wiederverwendung des 8092-Projekts. |
| ROADMAP.md | 4 | Historische Testergebnisse, Zuständigkeiten, Werkzeugstatus und weitere Prüfungen getrennt zusammenführen. 82 persönliche Schritte und offene Abnahmen kenntlich machen. |

### Technische Entscheidungen

Aus `frontend/src/Customers.jsx`

```jsx
const planned = new Set(['Beratungsdokumentation', 'Aufgaben'])
```

Die Registerreihenfolge entscheidet damit nicht mehr über die Verfügbarkeit. Insurance und Retirement verwenden dieselbe Kunden-ID. Die bestehende Verknüpfung aus der Beratung zum Spiegel bleibt erhalten. Die CSS-Bereiche für Versicherung und Vorsorge bleiben getrennt. Es gibt keine automatische Übernahme einer Versicherungsversion in einen Vorsorgevergleich.

Aus `backend/app.py`

```python
register_scenarios(app, db, Customer, ScenarioRevision, ProductTemplate, required)
insurance.register_insurance(app, db, Customer, required, insurance_tables)
```

Beide Registrierungen erhalten die bestehende Rechteprüfung. Die automatisch vereinigte Datei auth.py behält CSRF und getrennte Größenlimits bei (64 KiB für Szenarien, 1 MiB für Versicherung). Die Docker-Positivliste enthält beide Modulgruppen. LF für Paketdateien und requirements.txt stabilisiert den Build-Kontext auf Windows und Linux. Keine Paketversion geändert. FRONTEND_PORT und DEMO_PORT ändern nur den lokalen Port. Der Versicherungstest liest DEMO_PORT mit Standard 8081.

## Datenbank und API

Zehn Basistabellen für Benutzer, Kunden, Wechsel, Sitzungen, Fehlversuche, Gespräche, Erstgespräche, Beratungen, Nachträge und Aufgaben. Hinzu kommen insurance_contracts, insurance_benefits, insurance_plans, insurance_versions, insurance_measures sowie scenario_revisions und product_templates. Die Demo enthält zusätzlich ihre lokale Zuordnungstabelle.

[Separater Migrationstest](../../backend/tests/integration_0084.py) liest die Python-Dateien aus den drei Git-Objekten. Eigene temporäre SQLite-Dateien mit fiktiven Benutzern, Kunde und zwei Gesprächen sowie branchabhängigen Fachdatensätzen. Der Test vergleicht alle bestehenden Zeilen und Fremdschlüsseldefinitionen, prüft SQLite-Integrität und Referenzen und vergleicht beide Initialisierungen.

| Ausgangspunkt | Tabellen vorher → nachher | Erhaltene Zeilen | Befund |
| --- | --- | ---: | --- |
| Leer | 0 → 17 | 0 | Wiederholbar |
| main | 10 → 17 | 9 | Kunde, Login und Gesprächsbezüge erhalten |
| 008.1 | 15 → 17 | 16 | Einschließlich zweier Konzeptversionen |
| 008.2 | 12 → 17 | 12 | Einschließlich Vorlage und zweier Vergleichsversionen |

Alle vier Fälle bestanden. 28 Fremdschlüssel im Zielschema. Die 41 unterschiedlichen Kombinationen aus HTTP-Methode und API-Pfad entsprechen exakt der Vereinigung der regulären Ausgangsstände, ohne doppelte Registrierung. Dieser Strukturtest ergänzt die Funktionstests. Er umfasst keine vollständige Prüfung aller denkbaren Nutzdaten. Für künftige Spaltenänderungen reicht create_all allein nicht aus.

## Erste technische Prüfungen vor der persönlichen Abnahme

- Backend 128/128. Darin 72/72 mathematische Prüfungen, separat wiederholt, einschließlich 20 Referenzfällen. Die erste separate Auswahl mit PowerShell-Platzhalter fand keine Dateien. Mit beiden expliziten Namen erfolgreich.
- Alle 97 verschiedenen Python-Testfunktionen nach Pfad und Name aus beiden Eltern erhalten, einschließlich parametrisierter Fälle. Beim ersten Lauf waren die JS-Testdateien unverändert. Später kamen zwei Tests in insurance.test.js hinzu. Alle Backend- und Frontend-Pfade beider Eltern vorhanden.
- npm ci aus lokalem Cache, 28/28 Frontend-Tests, Lint und Produktionsbuild erfolgreich. pip check lokal und in beiden Backends erfolgreich. Die Container meldeten lediglich einen nicht beschreibbaren pip-Cache.
- Docker Desktop war bei Fortsetzung nicht erreichbar. Nach Start des vorhandenen Dienstes beide Konfigurationen mit beiden Compose-Schreibweisen validiert. Beide Projekte mit Build und Healthchecks gestartet. Vier gesunde Container. Keine alten Volumes eingebunden. Die zuvor vorhandenen Container waren nach dem Start des Dienstes gestoppt und wurden nicht durch Compose bearbeitet.
- Regulär 8082, Volume finansea-0084-reg_sqlite_data, 17 Tabellen, local_demo.py fehlt. Demo 8083, Volume finansea-0084-demo_demo_data, 18 Tabellen, local_demo.py vorhanden. Jeweils HTTP 200 für / und /api/status. GET /api/auth/demo regulär 404 und in der Demo 200.

## Browserprotokoll · technische Prüfung mit Edge und Playwright

Die beiden Skripte nutzen nur fiktive Akten. Erste Versuche im neuen Test scheiterten am Pflichtstern der Namensfelder und der Erwartung von Nachkommastellen bei ganzen Euro. Selektoren und Solltext an die vorhandene Darstellung angepasst, erneut erfolgreich ausgeführt. Technische Testakten und Entwürfe verbleiben im isolierten Demo-Volume.

| Nr. | Tatsächlich beobachtetes Ergebnis | Status |
| ---: | --- | --- |
| 1 | Schnelllogin mit Artur, Administrator und Marius | OK |
| 2 | Akte angelegt und aus Kundenliste wieder geöffnet | OK |
| 3 | Erstgespräch gestartet und pausiert | OK |
| 4 | Aktenhistorie zeigt Entwurf, Ergebnisgespräch mit Spiegel geöffnet | OK |
| 5 | Kfz-Vertrag mit 55,35 € je Zahlung angelegt | OK |
| 6 | Demokonzept erzeugt, bearbeitet, Version 2 gespeichert und Version 3 abgeschlossen | OK |
| 7 | Ersparnis 48 € jährlich, nach Änderung 36 €, nach Rückkehr 48 €. Fünf Jahre 240 € | OK |
| 8 | Bestands- und Vergleichs-PDF heruntergeladen, Text mit pypdf geprüft | OK |
| 9 | Finanzanalyse und Beispiel aus derselben Akte wie der Spiegel geöffnet | OK |
| 10 | 100 und 125 € monatlich bei 30 Jahren in der Oberfläche verifiziert | OK |
| 11 | (125 − 100) × 12 × 30 = 9.000 € zusätzliche Beiträge und Aufwand angezeigt | OK |
| 12 | Vereinheitlicht auf 100 €, Warnung entfällt, 36.000 € im Nullrenditebeispiel | OK |
| 13 | Persönliche Produktvorlage gespeichert, nach Neuladen erneut angewendet | OK |
| 14 | Entwurf gespeichert, Seite neu geladen, Produktname und Beitrag erneut geprüft | OK |
| 15 | Beide Kundenansichten, Versicherungs-Vollbild und Ausschluss privater Notiz geprüft | OK |
| 16 | Administrator übergibt an Marius. Akte bei Artur verschwunden. Marius sieht Bestand, keine privaten Entwürfe oder Vorlagen | OK |
| 17 | 390 px sowie 1280 bzw. 1366 px geprüft. Vorsorge ohne horizontalen Seitenüberlauf, Versicherungsdialog mobil sichtbar | OK |

### Wiederholung

Im Integrationsordner mit Python-Testumgebung, installiertem Edge und Playwright. [Docker-Start und Demokunden](../../README.md) vorher ausführen. Die Git-Prüfung benötigt die drei historischen Objekte und ist daher separat vom ZIP-tauglichen pytest-Lauf.

```powershell
python -B -m pip check
python -B -m pytest backend/tests -q -p no:cacheprovider
python -B -m pytest backend/tests/test_retirement_reference.py backend/tests/test_retirement_limits.py -q
python -B backend/tests/integration_0084.py
npm.cmd test --prefix frontend
npm.cmd run lint --prefix frontend
npm.cmd run build --prefix frontend -- --emptyOutDir=false
$env:DEMO_PORT = '8083'
python -B frontend/tests/insurance_demo.py
python -B frontend/tests/integration_demo.py
```

## Einordnung für das Seminar

Artur legte Auftrag, Funktionsumfang und Freigabegrenzen fest. Codex führte Git-Abgleich, Konfliktauflösung, Testskripte, technische Prüfungen und Dokumentationsentwurf aus. Quellen sind Auftrag 008.4, Git-Objekte, Integrationsplan vom 22.12. und die protokollierten Läufe. Für Marius ist in diesem Schritt kein eigener Beitrag belegt. Die [Übergabe](UEBERGABE-MARIUS.md) ist ein Vorschlag zur Abstimmung.

Für den Vortrag am 21.01.2027 (8 Minuten je Person) eignen sich die falsche Registerkennzeichnung bei positionsabhängiger Logik und der Vergleich der vier Datenbankzustände. Als Demo beide Werkzeuge in einer Akte öffnen, den Unterschied von 9.000 € erklären und die Beiträge angleichen. Für die Ausarbeitung (5–10 Seiten je Person, eindeutige Kapitelautorenschaft) Konfliktursache, Alternativen, Messwerte und Grenzen der automatisierten Tests trennen. Vollständige ZIP und Start mit `docker compose up --build` vor der Abgabe am 28.02.2027 bis 23:59 Uhr separat aus frischer Entpackung prüfen.

**Offen** bleiben Marius’ Prüfungen und Schnittstellenentscheidungen, separate Freigaben für Commit und Veröffentlichung sowie gemeinsames PR-Review. Schritt 12 zu 008.2a/b war nicht einzeln bestätigt. Keine Prüfung auf echten Kundendaten, keine Azure-Bereitstellung und kein Test einer finalen ZIP.

## 28.12.2026 · Nachtrag zu 008.4 · Persönliche Abnahme und Darstellungsänderungen

**Anlass und Beiträge.** Artur bestätigte im Anschlussauftrag die [zehn persönlichen Prüfschritte](../../ABNAHME-008.4.md) und meldete zwei Darstellungsfehler. Damit sind projektweit 92 Schritte bestätigt. Codex übersetzte die Rückmeldung in Anzeigeänderungen, ergänzte Regressionstests und wiederholte die technischen Prüfungen. Marius’ persönliche Abnahmen stehen aus. Die GitHub-Abfrage zeigte weiterhin main 02d28be, Versicherungsspiegel und PR-Kopf #1 e679c50 sowie Altersvorsorge 82b35e8. Keine weiteren veröffentlichten Branches oder PR-Köpfe sichtbar. Lokale Arbeit von Marius ist daraus nicht ableitbar.

**Ursache und Lösung.** Die Beschriftung verwendete immer die Mehrzahl. Feste Trennzeichen blieben auch bei leerem Tarif, fehlender Nummer oder fehlendem Beginn stehen. In `frontend/src/insuranceData.js` wählt `count === 1 ? ' Vertrag' : ' Verträge'` die korrekte Form. Die Funktion contractDetails entfernt leere Teile vor `.join(' · ')`. Die PDF-Ausgabe gruppiert Maßnahme und optionale Produktdaten entsprechend. Kein Eingriff in Speicherung, Berechnungen oder Rechte.

**Dateien.** Insurance.jsx, InsuranceForms.jsx, InsuranceView.jsx, insuranceData.js, insurance.test.js, backend/insurance_pdf.py und backend/tests/test_insurance.py. Ergänzt wurden Abnahmeprotokoll, Integrationsbericht, Übergabe für Marius, Projekttagebuch, Roadmap, Projektkonzept, Änderungsprotokoll, README und Zusammenarbeit.

**Nachprüfung.** 129/129 Backend-Tests einschließlich 72/72 erneut separat geprüfter mathematischer Tests, 30/30 Frontend-Tests, Lint, Build und pip check erfolgreich. Alle vier isolierten Datenbankübergänge erhalten vorhandene Zeilen und Versionen bei 17 regulären Tabellen, 28 Fremdschlüsseln und 41 API-Methoden/Pfad-Kombinationen. Beide Compose-Dateien in beiden Schreibweisen validiert, neu gebaut und gestartet. Alle vier Container gesund. Startseite und Status jeweils HTTP 200, Demo-Endpunkt regulär 404 und in der Demo 200. Beide Browserabläufe mit den 17 technischen Punkten erneut erfolgreich. Zusätzlicher Edge-Lauf mit 0, 1 und 2 Verträgen ohne Tarif und Vertragsnummer erfolgreich. Nur fiktive Daten im Demo-Volume. Der nur lesbare pip-Cache im Container verhinderte keine Prüfung.

**Hochschulbezug und nächste Schritte.** Für die Ausarbeitung zeigen die 10 persönlichen Schritte und drei neuen automatisierten Tests, wie Rückmeldungen aus einer Abnahme gezielt überprüft werden. Die Nacharbeiten erhöhen die persönliche Zählung nicht. Der lokale Merge ist zum Commit vorbereitet. Separate Freigaben für Abschlusscommit und Veröffentlichung, gegenseitiges Review sowie Abstimmung zu 009/010 stehen aus.

Vorgesehene Commit-Nachricht

> Versicherungsspiegel und Altersvorsorgevergleich integriert, getestet und persönlich abgenommen
