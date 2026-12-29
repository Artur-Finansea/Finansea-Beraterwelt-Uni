# 008.2c · Ergebnisse präsentieren und als PDF ausgeben

**28.12.2026 · Arturs Arbeitsbereich · Lokal umgesetzt, persönliche Prüfung offen**

## Ausgangspunkt

Der Integrationsstand `97d8dedeae402f35e3c3b1297d00901d0a02630a` enthielt bereits Versicherungsspiegel, Berechnung und Vergleichseditor. Beim Abgleich war PR #2 offen und bereit zur Prüfung. Sein Kopf und der veröffentlichte Integrationsbranch stimmten mit dem lokalen Commit überein. Main lag weiterhin auf 02d28be. Der Kopf von PR #1 lag auf e679c50. Es waren keine weiteren Branches oder PRs von Marius sichtbar. Sein lokaler Stand ist daraus nicht ableitbar.

Im neuen Worktree wurde der zunächst provisorisch benannte Branch nach Eingang der Datei in `feature/altersvorsorge-praesentation` umbenannt. Die früheren Worktrees und PRs bleiben unverändert. Kein Commit, Push, Merge oder Deployment für 008.2c.

## Fachliches Ziel und Aufbau

Die Leitfrage des Gesprächs lautet „Wie viel von der Differenz kommt aus den eigenen Einzahlungen?“ Die Referenz A bleibt sichtbar. Im Ergebnis können Berater bei mehr als zwei Produkten die Alternativen auswählen. Bei wenig Platz zeigt die Akte A und eine wählbare Alternative. Die Vorschau nennt die PDF-Auswahl vor der Freigabe. Die Kundenansicht enthält weder Eingabeformular noch interne Begründung.

Die ersten fünf Abschnitte behandeln Aufwand, Jahresverlauf, Kosten, Endkapital mit Ertrag und Rendite sowie Kaufkraft. Bei einer oder zwei zusätzlich eingegebenen Marktrenditen kommt ein sechster Abschnitt hinzu. Diese Annahmen bleiben temporär. Die Basisversion wird nicht überschrieben. Das ausgewählte Jahr bleibt beim Wechsel erhalten. Pfeiltasten, Direktauswahl, Vollbild und die Rückkehr zur zuletzt betrachteten Frage unterstützen das Gespräch.

## Datenfluss und Entscheidungen

React → Flask → Rechenkern → gefilterte Ergebnisstruktur → Präsentation oder PDF. Unter `/api/customers/{cid}/scenarios` liefern die POST-Aufrufe `/report` die Übersicht, `/present` die explizit freigegebene Kundenansicht und `/pdf` den PDF-Download. Der alte Präsentationsaufruf wurde erweitert. Alle drei Ausgaben nutzen dieselbe Struktur. Keine neue Tabelle. Keine externen Diagrammdienste.

Aktuelle Entwürfe durchlaufen die vorhandene Prüfung mit an Nutzer, Akte und Eingaben gebundener Bestätigung. Gespeicherte Ausgaben lesen ID und Version aus der berechtigten Akte. Die Ausgabe gespeicherter Vergleiche ist auf den Autor mit aktuellem Aktenrecht begrenzt. Fremde Stände bleiben auch für leseberechtigte Admins in der bisherigen Detailansicht einsehbar, ohne Exportfreigabe. Archivierte Akten erlauben keine POST-Ausgabe. Veraltete Anfragen liefern 409. Eine ausdrücklich aufgerufene ältere Version ist als historisch markiert. Neue Marktannahmen ändern keine Datenbankzeile. PDF-Dateien entstehen im Arbeitsspeicher, ohne öffentliche Dateiadresse.

Echter Ausschnitt aus `backend/retirement/report.py` für den Vortrag

```python
results = [web.summary(simulate(web.scenario(dict(products[i], market=rate)))) for i in selection]
```

Der Aufruf kopiert je Produkt die Eingaben, ersetzt ausschließlich die Marktrendite und verwendet den vorhandenen Monatskern. Der Modellstand bleibt 008.2a-1. Der Bericht differenziert die ausgegebenen Centwerte und Renditen auf vier Nachkommastellen. Bei abweichenden Starttagen oder Laufzeiten entfallen direkte Endwertdifferenzen. Die Kurven enden am jeweiligen Vertragsende. Ein Teiljahr endet mit seiner tatsächlichen Monatszahl. Eine bereits in der Marktrendite enthaltene Fondsgebühr wird nicht erneut addiert. Datenlücken und nicht bestimmbare Renditen bleiben kenntlich.

## Demonstration am 21.01.2027

[Isolierte Demo](http://127.0.0.1:8093) → Artur → Kunden → Paul Beispiel → Akte öffnen → Finanzanalyse → Vertrag A und Vertrag B → Kundenansicht. Die vorbereitete Version 1 entspricht A. Bei einem neuen Volume zuerst Demokunden erzeugen, Beispiel laden, Unterschied bewusst beibehalten, fiktive Begründung angeben und speichern.

| Schritt | Änderung in der Beratung | Tatsächlicher Befund in Übersicht, Präsentation und PDF |
| --- | --- | --- |
| A | 100 und 125 € nachschüssig pro Monat, 30 Jahre, sonst Nullwerte | 36.000 und 45.000 €. 9.000 € Mehrbeitrag, je 0 € Ertrag. |
| B | Sparverhalten → Vergleich vereinheitlichen → Beitrag von A auf B übertragen | Je 36.000 €. Die Kurven liegen übereinander. Die Warnung entfällt. |
| C | Kosten → Beta bei B auf 2 % setzen | A 36.000 €, B 35.280 €. 24 € je Jahr, insgesamt 720 €. |
| D | C speichern, im Ergebnis 6 % als zusätzliches Szenario eingeben | 97.451,30 € und 95.502,27 €. Abstand 1.949,03 € einschließlich entgangener Entwicklung, direkte Kosten bei B weiterhin 720 €. |

Für den Kurzvortrag A bis C zeigen. Bei A die Zuhörer zuerst nach der Ursache des höheren Kapitals fragen. Mit B die Einzahlungen angleichen. Erst dann bei C die Wirkung der Beitragskosten isolieren. D ist eine optionale Vertiefung. Die Werte stammen aus dem Modell mit fiktiven Vorgaben, ohne Steuer-, Renten- oder Garantieaussage.

## Prüfungen und Fehlerbehebung

| Bereich | Ergebnis |
| --- | --- |
| Ausgangsstand 008.4 | Dokumentiert 129 Backend- und 30 Frontend-Tests. Vor Änderungen 78 Vorsorge- und Szenariotests sowie 30 Frontend-Tests tatsächlich wiederholt. |
| Backend | 140/140 einschließlich 72 mathematischer Prüfungen. Die separat wiederholten 72 sind keine zusätzlichen Fälle. Elf neue Tests zu Berichten, Modellfällen und Zugriff. |
| Frontend | 33/33 einschließlich drei neuer Anzeigeprüfungen. Lint und Produktionsbuild ohne Fehler. |
| SQLite und API | Vier an echten Git-Ständen orientierte isolierte Prüfungen einschließlich leerer Datenbank. 17 reguläre Tabellen, 28 Fremdschlüssel, 43 Kombinationen aus API-Methode und Pfad. |
| Docker | Beide Konfigurationen in beiden Schreibweisen gültig. Build, Start und Healthchecks für vier Container. Startseite und Status HTTP 200. Demo-Endpunkt auf 8093 HTTP 200, auf 8094 HTTP 404. pip check lokal und in den Containern erfolgreich. Pip meldete im Container einen deaktivierten Cache. |
| Browser | Edge mit Playwright. Beide bisherigen Abläufe für Versicherung und Integration bestanden. A bis D und fünf Varianten durchlaufen. PDF-Text und echte Kundenantwort ohne synthetischen internen Prüfvermerk. Gespeicherten Stand erneut geladen. Auswahl von vier und fünf Produkten sowie mobil A und E geprüft. |
| Darstellung | 1366 × 768 und 390 × 844. Vollbild und Escape, Pfeiltaste, direkte Wahl, Jahr 12, Rückkehr mit Abschnittsfokus, lange Tarifnamen. Poppler-Renderings aller 40 Seiten für A/B/C (je 7), D (8) und fünf Varianten (11) visuell kontrolliert. Beim letzten Browserlauf waren die PDF-Seiteninhalte bytegleich mit den geprüften Rendergrundlagen. |

Anfangs erzeugten abschließende Abstandselemente leere Folgeseiten. Sechs der elf neuen Backend-Tests scheiterten daran. Abstände zwischen die Abschnitte verschoben und die Jahrestabellen verdichtet. Poppler meldete fehlende Anzeige-Ersatzschriften Symbol und ArialUnicode. Deutsche Texte und Eurozeichen waren in den geprüften Seiten sichtbar. Die mobile Variantenwahl überschritt bei langen Bezeichnungen die verfügbare Breite. Die Auswahl wurde begrenzt und der Test wiederholt. Beim Rücksprung muss erst die asynchron geladene Übersicht vorhanden sein. Nach einer Lint-Warnung übernimmt der Editor den Fokus über eine Rückruffunktion.

### Wiederholung in PowerShell mit aktivierter Python-Testumgebung

Die Browserläufe setzen Edge, Playwright, die separate Demo und fiktive Kunden voraus. Sie erzeugen zusätzliche fiktive Akten. Screenshots und Downloads bleiben unter dem von Git ignorierten Ordner instance.

```powershell
python -B -m pytest backend/tests -q -p no:cacheprovider
python -B backend/tests/integration_0084.py
npm.cmd test --prefix frontend
npm.cmd run lint --prefix frontend
npm.cmd run build --prefix frontend -- --emptyOutDir=false
$env:DEMO_PORT = '8093'
python -B frontend/tests/insurance_demo.py
python -B frontend/tests/integration_demo.py
python -B frontend/tests/retirement_demo.py
```

[Start- und Stoppbefehle](../../README.md#0082c--lokale-vorführung)

## Dateien und Verantwortung

- Backend in `backend/scenarios.py`, `backend/retirement/report.py` und `backend/retirement/pdf.py`. Prüfungen in `backend/tests/test_reports.py` und `backend/tests/integration_0084.py`.
- Frontend in `frontend/src/Retirement.jsx`, `VorsorgeReport.jsx`, `VorsorgeReport.css` und `api.js`. Prüfungen in `frontend/tests/report.test.js`, `retirement_demo.py` und `integration_demo.py`.
- Dokumentation in README, PROJECT, ROADMAP, CHANGELOG, PROJEKTTAGEBUCH, ABNAHME-008.2c und diesem Bericht.

Artur wählte die Kombination aus Übersicht und Präsentation und gab den Auftrag samt Kontrollfällen frei. Codex erstellte Umsetzung, Testskripte und Dokumentation im lokalen Worktree. Quellen sind der Auftrag Codex-Auftrag-008.2c.md, die Git-Stände, der Rechenkern und die technischen Läufe. Für Marius ist kein Beitrag zu diesem Schritt belegt. Seine persönliche Prüfung ist ausstehend. 009 und 010 blieben unberührt.

**Grenzen.** Keine externe Tarifvalidierung, keine echte Kundenakte, kein physischer Projektor und keine Prüfung sämtlicher Browser oder Druckermodelle. Historische Vergleiche mit fremder Modellversion werden nicht neu interpretiert. Die 92 persönlichen Prüfschritte bleiben unverändert. Arturs Abnahme von 008.2c, Marius’ Prüfung sowie Freigaben zur Veröffentlichung stehen aus.

## 28.12.2026 · Technische Nachprüfung vor der persönlichen Abnahme

Artur bat um Bestätigung der Nachweise und Vorbereitung des gespeicherten Beispiels. Der technische Wiederholungslauf ergab 140/140 Backend-Tests in 60,75 s, 33/33 Frontend-Tests, erfolgreiche Lint- und Build-Läufe, intakte Python-Abhängigkeiten und vier erfolgreiche isolierte Datenbankprüfungen. Der erste Backend-Versuch im schreibgeschützten Worktree stockte beim Test mit temporärem Datenbankverzeichnis. Codex beendete diesen Versuch und prüfte die gesamte Suite mit Schreibzugriff auf den separaten Worktree. Beim statischen Rendern meldet React eine Warnung zum mehrteiligen SVG-Titel der Datenpunkte in `frontend/src/VorsorgeReport.jsx`. Die geprüften Werte stimmen überein. Die Warnung bleibt zur Nacharbeit offen.

Beide Compose-Dateien waren mit beiden Befehlsvarianten gültig. Beide Demo-Dienste meldeten sich gesund. Startseite, Status und Demo-Endpunkt auf Port 8093 antworteten mit HTTP 200. Der reguläre Kontrollstart und die vollständigen Edge-Läufe einschließlich Mobilformat stammen aus der Implementierungsprüfung oben. Für die Nachprüfung wurden die fünf vorhandenen PDF-Ausgaben erneut ausgewertet. Alle 40 Seiteninhalte entsprachen den visuell kontrollierten Fassungen. Die Kontrollwerte waren enthalten, der interne Prüfvermerk fehlte. Beim Öffnen der Akte war der ursprüngliche Vergleich als Version 2 abgeschlossen. Für die Abnahme legte Codex deshalb unter Paul Beispiel in der isolierten Demo einen separaten Vergleich an. „Vertrag A · Vertrag B – Berechnet · Version 1“ ließ sich nach dem Speichern erneut öffnen. Der alte Abschluss blieb erhalten. Keine persönliche Wertung vorweggenommen.

## 29.12.2026 · Gemeinsamer Stand mit 008.2d

Die zuvor offene SVG-Warnung wurde in 008.2d behoben. Der neue Test für Diagrammtitel und der Browserlauf ohne unerwartete Konsolenmeldungen sind bestanden. [Gemeinsamer Prüflauf und Integrationshinweise](../008.2d/Artur.md). Die persönliche Prüfung von 008.2c bleibt offen. Arturs Verzicht betrifft 008.2d. Die Zahl der bestätigten Schritte bleibt bei 92.
