# 008.1 · Versicherungsspiegel und interaktiver Versicherungsoptimierer

**Entwicklungsbericht für Artur und Übergabe an ChatGPT · 16.12.2026**

Basis `02d28be3b97e5cb9442dff96eee167298260feaf`. Lokaler Arbeitsstand auf `feature/versicherungsspiegel`. Bei der Remote-Prüfung zeigten dieser Branch und `main` auf denselben Ausgangscommit. Freigabe für Commit und Push nur auf dem Feature-Branch sowie einen Pull Request gegen `main`. Kein Merge. [Prüfplan](../../ABNAHME-008.1.md) und [Abstimmung zu 009](Abstimmung-009.md).

## Abschlussprüfung und persönliche Abnahme am 16.12.2026

Artur bestätigte laut Abschlussmeldung Versicherungsbestand 5/5, Optimierung 7/7, Kundenpräsentation und PDF 4/4 sowie Sicherheit und Historisierung 2/2. Damit sind 18/18 und mit den vorigen 53 insgesamt 71 persönliche Prüfungen bestanden. Keine Verbesserungswünsche. Der [Abgleich](../../ABNAHME-008.1.md) trennt bestätigte Bereichsergebnisse von nicht nummerierten Einzelnachweisen. Marius’ Abnahmen und seine Rückmeldung zu 009 stehen aus.

Codex wiederholte zur Veröffentlichung pytest mit isolierten Datenbanken (50/50 in 27,03 s), Frontend-Tests (22/22), Lint, Build mit Erhalt der Ausgaben und die Validierung der beiden Compose-Dateien. Alle erfolgreich. Ein weiterer automatisierter Edge-Lauf auf der bestehenden gesunden Docker-Demo bestand einschließlich Vollbild, PDF-Downloads und Historie. Er legte eine weitere fiktive Akte an. Kein neuer Containerstart oder erneutes visuelles PDF-Review beim Abschluss. Die folgenden Implementierungsnachweise beschreiben die früheren Läufe.

## Fachlicher Auftrag und Prozess

Artur formulierte laut eingefügtem Auftrag 008.1 die Anforderungen an Bestand, Optimierung, Ergebnisgespräch, Präsentation, PDF und Schutz der Kundendaten. Die Akte aus 008 hatte dafür einen Platzhalter. Im neuen Ablauf erfasst der Berater den Bestand einmal, bildet mehrere Alternativen, begründet Unterschiede und dokumentiert Entscheidungen. Im Ergebnisgespräch öffnen Berater und Kunde denselben gespeicherten Stand. Weder Vorschlag noch Zustimmung ändern den Bestand. Die fachliche Beurteilung bleibt beim Berater.

1. **IST erfassen.** Verträge sind über IDs eindeutig, auch bei gleicher Sparte. 18 Vorlagen und freie Sparten, eigene Leistungsfelder, Tarifquellen, Termine, Personen, Prüfdatum und Betreuungsangaben sind möglich. Eine leere Leistung wird „Unbekannt“. Ein fehlender Preis ist kein Nullbeitrag.
2. **SOLL entwickeln.** Ein Konzept enthält beliebig kombinierbare Maßnahmen. Pro Bestandsvertrag ist innerhalb eines Konzepts eine Maßnahme möglich, um Doppelzählung zu vermeiden. Neuabschlüsse haben keinen Bestandsverweis. Für alternative Varianten ein weiteres Konzept anlegen. Nicht ausgewählte Verträge laufen rechnerisch weiter.
3. **Entscheiden.** Beibehalten, Prüfen und Zurückstellen lassen die Beitragshöhe unverändert. Wechsel und Anpassung ersetzen rechnerisch den bisherigen Beitrag. Kündigung setzt den künftigen Betrag im Szenario auf null. Neuabschluss ergänzt ihn. Alle Maßnahmen fließen unabhängig von der Kundenentscheidung in das dargestellte Gesamtszenario ein. Für eine reduzierte Variante ein eigenes Konzept erstellen.
4. **Umsetzung dokumentieren.** Kundenentscheidung, Annahme durch den Versicherer und bestätigtes Umsetzungsdatum sind getrennt. Bei Wechsel und Neuabschluss erfordert eine Bestätigung die Annahme des Versicherers. Das Datum darf nicht in der Zukunft liegen. Tatsächliche Änderungen separat im Bestand erfassen. Nach dem Abschluss bleibt der Konzeptstand eingefroren. Keine Anträge, Kündigungen oder sonstigen Außenaktionen.
5. **Ausgeben.** Ein PDF für den aktuellen Bestand und ein PDF je gespeicherter Vergleichsversion. Die Ausgabe unterstützt das Gespräch. Die umfassende Beratungsdokumentation bleibt 008.3 vorbehalten.

## Architektur und Datenmodell

`backend/insurance.py` enthält einen eigenen Flask-Blueprint und fünf zusätzliche SQLAlchemy-Tabellen. `backend/app.py` registriert die Modelle einmal vor `create_all()` und bindet die Routen an die vorhandene Sitzungsprüfung. Der Start legt nur fehlende Tabellen an. Bestehende Tabellen bleiben erhalten.

| Tabelle | Funktion |
| --- | --- |
| `insurance_contracts` | Akte, Ersteller, Revision, Vertragsfelder und private Notizen nach Autor-ID |
| `insurance_benefits` | Je Vertrags-ID mehrere Bezeichnungen und Werte |
| `insurance_plans` | Kunde, ursprünglicher Autor, Revision und Abschlussstatus |
| `insurance_versions` | Eindeutige Kombination aus Konzept und Versionsnummer, Bearbeiter und unveränderlicher JSON-Stand mit Zeitpunkt, IST, SOLL, Bewertungen, Beträgen und Freigabe |
| `insurance_measures` | Je Version Maßnahmen mit optionaler Vertrags-ID, Kundenentscheidung und strukturierten Vorschlagsfeldern |

Die Beziehungen sichern Fremdschlüssel. Variable Tarifangaben und berechnete Stände sind JSON. Dadurch bleiben ältere Berechnungen auch bei späteren Änderungen der Rechenregeln lesbar. PDF-Dateien entstehen bei Bedarf aus gespeicherten Werten. Erstellungsdatum und Layout können sich bei neuer Ausgabe ändern. Eine unveränderliche Archivierung der PDF-Datei selbst erfolgt nicht.

`backend/insurance.py` verwendet SQLAlchemy-Versionierung und prüft zusätzlich die gesamte Bestandsbasis. Beispiel für die zweite Prüfung.

```python
if data.get("basis") != {str(k): v["revision"] for k, v in records.items()}:
    return conflict(None)
```

Eine abweichende Revision, ein anderer Bestand oder ein bereits abgeschlossenes Konzept verhindert die Speicherung mit HTTP 409. Aktuellen Stand neu öffnen und Angaben vergleichen. Keine automatische Konfliktauflösung. Beim Fortsetzen eines alten Entwurfs muss eine geänderte Basis bestätigt werden. Die Vorschlagswerte und fachlichen Bewertungen sind dabei manuell zu überprüfen.

## REST und Integration

Unter `/api/customers/{cid}/contracts` gelten die folgenden relativen Pfade. Schreibzugriffe laufen über `frontend/src/api.js` mit CSRF-Token. Die PDFs werden als Dateidownload ausgeliefert.

| Methode und Pfad | Ergebnis |
| --- | --- |
| GET am Basispfad | Berechtigter Bestand, Optionen, Kundenauswahl der Daten und Konzeptliste |
| POST am Basispfad, PATCH `/{id}` | Vertrag anlegen oder vollständig mit Revision aktualisieren |
| POST `/preview` | Vergleich ohne Speicherung |
| POST `/plans`, PATCH `/plans/{id}` | Konzept anlegen oder Version ergänzen, optional abschließen |
| GET `/plans/{id}/{version}` | Gespeicherter Vergleich und Maßnahmen |
| GET `/pdf`, GET `/plans/{id}/{version}/pdf` | Bestand oder versionierter Vergleich |

`Customers.jsx` ersetzt nur den Platzhalter Versicherungsverträge. `History.jsx` öffnet dieselbe Ansicht in einer Folgeberatung, auch im Ergebnisgespräch. Der Zugriff erfolgt über die Akte. Keine automatische Änderung oder feste Verknüpfung eines Gesprächs mit einer bestimmten Version. Für 008.3 müssen Gesprächs-ID, Konzept-ID und ausgewählte Version ausdrücklich zugeordnet und die Rechte erneut geprüft werden.

`Insurance.jsx` verwaltet Auswahl, Laden und Speichern. `InsuranceForms.jsx` stellt die Felder und die Bewertung durch den Berater bereit. `InsuranceView.jsx` zeigt Balken, Tabellen, Filter, Vollbild und das Sparbeispiel. Die Live-Vorschau fragt nach 400 ms Eingabepause den Server. Überholte Antworten werden verworfen. Entwürfe müssen vor dem Verlassen gespeichert werden. `insuranceData.js` enthält Vorlagen, Demo-Beispiele und Rechenhilfen. `insurance.css` verwendet die bestehenden Farben und eigene Klassennamen.

## Berechnung und Annahmen

`backend/insurance_math.py` validiert Dezimalstrings mit Punkt oder Komma und maximal zwei Nachkommastellen. `Decimal` und `ROUND_HALF_UP` vermeiden binäre Rundungsfehler bei Beiträgen.

```python
FACTORS = {"Monatlich": 12, "Vierteljährlich": 4, "Halbjährlich": 2, "Jährlich": 1}
change = None if None in (old, new) else new - old
```

Jahresbetrag = Zahlbetrag × Faktor. Der Monatswert entspricht einem Zwölftel des Jahreswertes. Erst die jeweilige Ausgabe wird kaufmännisch auf Cent gerundet. Sparten und Gesamtsumme entstehen aus Jahresbeträgen. Die Summe gerundeter Monatszeilen kann daher um Cent abweichen. Prozent = Differenz / bisheriger Jahresbetrag × 100, bei Basis null oder fehlenden Werten ohne Prozentangabe. Einmalige Kosten bleiben separat. Die Fünfjahreszahl ist die fünffache Jahresdifferenz bei konstanten Beiträgen.

Aktive und gekündigte Verträge werden bis zur manuellen Statusänderung berücksichtigt. Beantragte, beitragsfreie und beendete Verträge zählen nicht zum laufenden Beitrag. Keine zeitanteiligen Berechnungen oder automatischen Fristen. Bei unbekanntem laufendem Beitrag bleiben betroffene Summen unvollständig. Die Berechnung verwendet in allen Sparten das allgemeine Beitragsfeld. Freie Leistungsangaben wie Zahlbeitrag oder Rentenhöhe sind beschreibend.

**Fiktives Beispiel.** Privathaftpflicht 12 € monatlich wird zu 72 € jährlich, also 72 € günstiger im Jahr. Die höhere Selbstbeteiligung ist eine Verschlechterung. Beim Hausrat erhöhen 51 € vierteljährlich statt 90 € halbjährlich den Schutz für Fahrräder und kosten jährlich 24 € mehr. Zusammen 324 € gegenüber 276 € pro Jahr, 27 € gegenüber 23 € pro Monat. 48 € jährlich oder 240 € in fünf Jahren gespart, separat 25 € einmalige Kosten.

**Sparbeispiel.** Monatlicher Faktor aus effektiver Jahresrendite r als (1+r)^(1/12). Nachschüssige Einzahlung über n Monate, Endwert = Rate × (Faktor^n − 1) / (Faktor − 1). Bei null Prozent gilt Rate × n. Wertzuwachs = Endwert minus Einzahlungen. 20 Jahre und 3 % sind veränderbare Beispielwerte ohne Marktprognose. Keine Kosten, Steuern oder Inflation. `savingsTransfer(view)` liefert nur bei Ersparnis Monatsbetrag, EUR und Zeitpunkt. 008.2 darf diesen Wert erst nach ausdrücklicher Auswahl und erneuter Prüfung der Quelle übernehmen. Kein automatischer Datentransfer.

## Sicherheit und PDF

Flask prüft aktive Sitzung, Rolle und zugehörige Akte für jede Route einschließlich PDF. Archivierte Akten sind schreibgeschützt. Berater sehen nur eigene Akten. Admins können alle Akten und Konzepte verwalten. Private Vertragsnotizen sind je Autor getrennt, auch bei Bearbeitung durch die Administration. Nach Übergabe sieht der neue Berater den aktuellen Bestand, aber nur ausdrücklich freigegebene Schlussversionen fremder Konzepte. Entwürfe und frühere Versionen bleiben verborgen.

`public(c)` wählt freigegebene Felder explizit aus. Scheinnummer, versicherte Person, Versicherungsnehmer, private Notizen und Verwaltungsangaben gehen nicht in das Vergleichsmodell ein. Leistungswerte, Prüfstatus, Quellen, Tarifangaben und Begründungen sind kundenöffentlich. Freitexte werden nicht automatisch auf sensible Inhalte geprüft. Ausschließlich fiktive Angaben ohne Gesundheitsdaten verwenden.

`backend/insurance_pdf.py` nutzt ReportLab mit Kopfzeile, Seitenzahlen, wiederholten Tabellenüberschriften, umbrochenen Texten und maskierten Eingaben. `KeepTogether` gruppiert überschaubare Vertragsblöcke. Große Blöcke können über mehrere Seiten laufen. PDF-Tests lesen Text mit pypdf. Das optionale Skript `frontend/tests/insurance_demo.py` verwendet Playwright mit installiertem Edge. Es legt pro Lauf eine neue fiktive Akte an und speichert Nachweise im ignorierten `instance`-Verzeichnis.

## Entwicklungsprobleme und Prüfungen

- Das allgemeine Anfragelimit von 16 KiB wäre für mehrere Maßnahmen zu klein. `backend/auth.py` setzt vor dem ersten JSON-Lesen nur für diesen Blueprint 1 MiB. Ein Test überträgt 20 Maßnahmen mit langen Texten. Der Bestand selbst hat keine feste Anzahlgrenze. Große Einzelkonzepte unterliegen dem Anfragelimit.
- Explizite Dateilisten in Dockerfile und .dockerignore mussten ergänzt werden. Die beiden bisherigen Tests mit exakten Tabellenlisten berücksichtigen fünf neue Tabellen.
- Beim ersten Lint-Lauf erschien eine Warnung zum Export einer Hilfsfunktion. Der unnötige Export wurde entfernt. Der zweite Lauf war sauber.
- Beim ersten PDF-Vergleich stand die zweite Leistungstabelle allein auf Seite 2. Nach Gruppierung wurden beide PDFs neu heruntergeladen, mit Poppler gerendert und alle drei Seiten visuell geprüft. Keine sichtbaren abgeschnittenen Beispielinhalte. Poppler meldete fehlende Anzeigeschriften Symbol und ArialUnicode. Deutsche Umlaute und Eurozeichen waren lesbar. Beliebige fremde Schriftsysteme wurden nicht geprüft.

| Prüfung am 16.12.2026 | Ergebnis |
| --- | --- |
| pytest mit isolierten Datenbanken | 50/50 in 25,72 s, davon 7 neue Tests einschließlich Migration von 008, Konflikten, Rechten, langer PDF und Status |
| Frontend mit Node und Vite | 22/22, davon 4 neue Tests |
| Oxlint und Vite-Build mit Erhalt alter Ausgaben | Erfolgreich |
| Compose-Konfiguration regulär und Demo | Beide gültig |
| Docker-Demo auf 127.0.0.1:8081 | Zweimal gebaut und gestartet, beide Dienste gesund |
| Automatisierter Edge-Lauf in der Docker-Demo | Zwei erfolgreiche Läufe. Anlage, Demo, Entscheidungen, Speicherung, Abschluss, Bestand ändern, PDF, Ergebnisgespräch und Vollbild. Zweiter Lauf zusätzlich mit Spartenfilter, fünf Jahren und Live-Änderung von 48 auf 36 und zurück auf 48 € Ersparnis |
| Sichtprüfung | Desktop und 390 Pixel breite Kundenansicht im ersten Lauf. Bestands-PDF eine Seite, Vergleich zwei Seiten in beiden Läufen |

In der Implementierungsphase noch keine persönliche Abnahme, kein Azure-Test, kein regulärer Containerstart und kein Test mit echter Kundendatenbank. Die Demo-Akten bleiben erhalten. Konflikte wurden mit konkurrierenden Revisionen technisch geprüft, kein gleichzeitiger Lasttest.

## Beiträge, Grenzen und nächste Schritte

Artur verantwortet den fachlichen Auftrag und die Projektorganisation. Codex erstellte Code, Tests, Demo-Daten, PDF- und Browserprüfungen und die Dokumentation. Arturs spätere Abnahme ist oben dokumentiert. Für die Ausarbeitung eignen sich die Trennung von Entscheidung und Umsetzung, der Nachweis stabiler Versionsstände und die Gegenüberstellung von Preis und Leistungsqualität.

Für Marius sind insbesondere `backend/app.py`, `backend/auth.py`, die Docker-Dateilisten, die Tabellenprüfungen und `Customers.jsx` gemeinsame Stellen. Die Navigation in `App.jsx`, Aufgaben und Dashboard bleiben unverändert. Die [Abstimmungsvorlage](Abstimmung-009.md) beschreibt eine mögliche Übergabe. Noch keine bestätigte Vereinbarung. Vor einer Integration Aufgabenrechte, Doppelanlage und Zählweise klären.

Offen sind Marius’ persönliche Abnahme, der Umgang mit abgelehnten Maßnahmen in einer zusätzlichen akzeptierten Variante sowie die spätere Auswahl eines Gesprächs für 008.3. Kein Commit, Push oder Merge ohne Freigabe.
