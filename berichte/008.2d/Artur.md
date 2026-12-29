# 008.2d · Interaktive Beratung und Kostenwirkung

**29.12.2026 · Arturs Arbeitsbereich · Lokal umgesetzt, persönliche Prüfung übersprungen**

## Ausgangspunkt und Abgrenzung

Arturs Auftrag vom 28.12.2026 verlangt eine verständliche Kostenrechnung und eine rücksetzbare Simulation. Arbeitsgrundlage ist der lokale Stand von 008.2c im vorhandenen Worktree von `feature/altersvorsorge-praesentation`, HEAD `97d8dedeae402f35e3c3b1297d00901d0a02630a`. Die Basis allein enthält 008.2c noch nicht. Die 19 bereits veränderten oder neuen Dateien sowie sieben angrenzende Quellen wurden vor der Bearbeitung außerhalb des Repositorys gesichert. Das lokale Manifest enthält Status und SHA-256-Prüfsummen. Kein Datenbankinhalt, kein Build und keine Zugangsdaten gehören in diesen Nachweis. Die veröffentlichten Branches beim Abgleich waren main, beide fachlichen Feature-Branches und die Integration. Kein Eingriff in andere Worktrees, PRs oder 009/010.

Im Ausgangsstand gab es bereits eine Übersicht, fünf Präsentationsabschnitte, eine sechste Seite für zusätzliche Marktrenditen und PDF. Die neue Simulation kann alle Abschnitte mit einer temporären Kopie durchlaufen. Finanzmathematik, Modellversion 008.2a-1, Datenbankschema und gespeicherte Stände bleiben erhalten. Keine Aussagen zu realen Tarifen, Steuern, Verrentung, Entnahme oder Amortisation.

## Vom Eingabefeld zum Kundenbericht

Die Berateransicht zeigt die wesentlichen Kennzahlen in zwei bis fünf Produktkarten. Auf einem schmalen Bildschirm bleibt neben A eine wählbare Alternative. Präzise Felder ergänzen die Regler. Der Regler deckt den im Gespräch häufig benötigten Teil des Wertebereichs ab. Das Eingabefeld akzeptiert innerhalb der Modellgrenzen auch andere Werte. Die Auswahl „Beide Varianten“, „Alle Varianten“ oder „Nur …“ gilt jeweils für die nächste Änderung. Die Laufzeit wird in Jahren angezeigt. Restmonate bleiben erhalten. Eine durchgehende Beitragszahlung folgt der geänderten Laufzeit. Eine schon vorher kürzere Beitragsdauer bleibt fest. Der Server meldet unzulässige Kombinationen. Bestandspläne können in der Vorschau nur mit anderen Markt- und Inflationsannahmen gerechnet werden.

`useReport.js` wartet 240 ms nach der letzten Änderung. Eine ältere Antwort darf den angezeigten Stand nicht ersetzen. Der gespeicherte Vergleich wird nicht kopiert und zurückgeschrieben. Die normale Speicherroute weist Simulationsdaten zurück. Während der Vorschau sind Speichern und Abschluss gesperrt. Mit „Zurücksetzen“ entfällt die temporäre Änderung. Zusätzliche Renditeszenarien haben eigene Felder und bleiben unabhängig erhalten.

Die drei POST-Ziele `report`, `present` und `pdf` im bisherigen Szenariomodul verwenden dieselbe freigegebene Struktur. Die optionale Liste `simulation` enthält je Variante nur die geänderten Felder. Für eine gespeicherte Version prüft Flask zuerst Sitzung, Aktenrecht, Autor und Version. Auch bei einer Simulation gelten CSRF, Archiv- und Versionsschutz. Abweichungen werden erneut geprüft. Für die temporäre Bestätigung wurde eine Gültigkeit von 15 Minuten ab Prüfung gewählt. Sie ist an Person, Akte, Ausgangsdaten, Versionsbezug und Eingaben gebunden. Geänderte oder abgelaufene Bestätigungen erlauben keine Kundenausgabe. Gespeicherte Bestätigungen des Ausgangsfalls bleiben unverändert. „Kosten präsentieren“ benötigt eine Freigabe. Die PDF-Vorschau nennt die Variante und den Stand vor der Freigabe. Private Vermerke werden nicht ausgegeben.

## Berechnungsnachweis

In `backend/retirement/whatif.py` bleiben der Zahlungsplan, das aktuelle Altvermögen, die Marktannahme, externe Zahlungen und Finanzierung gleich. Eine am Stichtag anfallende Differenz zwischen Ausgangswert und Übertragungswert ist im Modell ein interner Abzug. Deshalb beginnt der Gegenlauf ohne diesen Abzug beim gleichen Anfangsvermögen. Historisch bezahlte Kosten werden nicht rekonstruiert.

```python
reference = simulate(replace(actual, costs=retained, transfer=actual.initial))
difference = Decimal(without) - Decimal(summary["closing"])
removed = Decimal(summary["internal"]) - reference.total.internal
```

Der Anteil aus der Wertentwicklung ergibt sich aus `difference - removed`. Für die Anzeige stimmen wir die Differenz der beiden auf Cent ausgewiesenen Endwerte mit den angezeigten internen Abzügen ab. Beide Kapitalverläufe stammen aus dem gleichen Monatsmodell. Die Kundenrendite hat in den Details vier Dezimalstellen. Die Karten verwenden zwei Stellen. Eine negative Rendite kann einen vermiedenen Verlust erzeugen. Bereits in der Rendite enthaltene Fondskosten sind nicht isolierbar und bleiben in beiden Läufen enthalten. Die Gesamtkosten bleiben dann offen. Bei verschiedenen Laufzeiten oder Stichtagen wird kein gemeinsamer Endwertabstand ausgewiesen.

Im fiktiven Beispiel C beträgt der Abzug bei B 2 % von 100 € je Zahlung. Über 360 Zahlungen ergeben sich 720 €. Im Szenario D wachsen die monatlich abgezogenen 2 € nicht mit. Die Differenz von 97.451,30 € und 95.502,27 € ergibt 1.949,03 €. Davon sind 1.229,03 € entgangene Wertentwicklung. Der Term ist keine zusätzliche Gebührenbuchung. Die Übereinstimmung mit dem Abstand zwischen A und B ergibt sich in diesem Beispiel aus ansonsten gleichen Annahmen.

## Nachweise und Grenzen

| Kontrollfall | Tatsächliche Werte im Prüflauf |
| --- | --- |
| A · 100 / 125 € nachschüssig, 0 % | Hinweis vor Bestätigung. 36.000 / 45.000 €, beide 0 € Ertrag. 9.000 € aus Beiträgen. |
| B · Beiträge angeglichen | 36.000 / 36.000 €, überlagerte Verläufe, alter Hinweis entfallen. |
| C · Beta 2 % nur bei B | 36.000 / 35.280 €, 720 € interne Kosten und 0 € entgangener Ertrag. |
| D · beide 6 % | 97.451,30 / 95.502,27 €. Gegenrechnung bei B ergibt 720 € + 1.229,03 € = 1.949,03 €. |
| E · zusätzlich 2 % Inflation | Nominal wie D, Kaufkraft 53.800,02 / 52.724,02 €. Rücksetzen ergibt wieder C. |

- Auf demselben Worktree vor der Umsetzung 140 Backend- und 33 Frontend-Tests. Nach der Umsetzung 149/149 und 37/37. 72 mathematische Prüfungen sind im Backend enthalten. Lint, Build mit Erhalt der Ausgaben und pip check erfolgreich. Vier isolierte Initialisierungen bzw. Migrationen mit 17 Tabellen, 28 Fremdschlüsseln und 43 API-Methoden/Pfaden erfolgreich.
- Zusätzliche Tests prüfen unterschiedliche Laufzeiten, Bestandswerte, Finanzierung, negative Rendite, nicht bezifferbare Kosten, fehlende Eingaben, Zugriff, alte Bestätigungen und Versionen sowie zwei bis fünf Varianten. Der erste Ablauftest verstellte auch die Sitzung. Der korrigierte Test datiert nur die Testbestätigung zurück.
- Beide Compose-Schreibweisen für beide Dateien validiert. Lokaler Docker-Start mit separaten Projekten auf 8095 und 8096, alle vier Dienste gesund. Startseite und Status antworteten mit 200. Der Demo-Endpunkt lieferte in der Demo 200 und im Normalbetrieb 404. Der reguläre Kontrollstart wurde gestoppt. pip meldete einen deaktivierten Container-Cache, aber intakte Abhängigkeiten.
- Edge über Playwright mit 1366 × 768 und 390 × 844 Pixeln. Bestehende Versicherungs- und Integrationsabläufe waren erfolgreich. A bis D wurden aus Übersicht, Kundenansicht und tatsächlich heruntergeladenem PDF abgeglichen. Zusätzliche Szenarien einschließlich 6 % und −1 %, fünf Varianten, lange Namen, Warnungswechsel, schnelle Eingaben, bewusst verspätete Antwort nach Reset, Vollbild, Abschnittsrückkehr und E geprüft. Der erste Konsolencheck beanstandete den erwarteten einmaligen 401 vor Anmeldung bei `/api/auth/me`. Dieser Abruf wird jetzt explizit geprüft. Keine weiteren Konsolenfehler oder Warnungen. Der SVG-Titel ist ein einzelner Text. Das Diagramm misst seine verfügbare Breite, nachdem links auf dem Mobilformat Ziffern fehlten. Die Prüfung kontrolliert jetzt die Textgrenzen. Simulierte Berührung und Mausbewegung am Diagramm sowie Tastatureingaben am Jahresregler und an allen vier Simulationsreglern bestanden.
- Sechs finale PDFs mit 47 Seiten gerendert und als Seitenübersichten visuell geprüft. A, B, C und Live-D je sieben Seiten, D als Zusatzszenario acht und der Fünfervergleich elf. Ein Umbruch mitten in der Zusammenfassung bei fünf Varianten wurde korrigiert. Poppler meldete fehlende Ersatzschriften für Symbol und ArialUnicode. In den geprüften Ausgaben waren Umlaute und Eurozeichen sichtbar. Kein Test mit physischem Mobilgerät, Beamer oder Papierausdruck.

## Reproduzieren und vorführen

Die [README](../../README.md) beschreibt den isolierten Start. Mit aktivierter Python-Testumgebung, installiertem Edge und Playwright im Worktree ausführen. Die Browserläufe erzeugen fiktive Akten im Demo-Volume. Downloads bleiben im ignorierten Verzeichnis `instance`.

```powershell
python -B -m pytest backend/tests -q -p no:cacheprovider
python -B backend/tests/integration_0084.py
npm.cmd test --prefix frontend
npm.cmd run lint --prefix frontend
npm.cmd run build --prefix frontend -- --emptyOutDir=false
$env:DEMO_PORT = '8095'
python -B frontend/tests/insurance_demo.py
python -B frontend/tests/integration_demo.py
python -B frontend/tests/retirement_demo.py
```

**Vortragsvorschlag für Artur am 21.01.2027**
In Paul Beispiels Finanzanalyse zuerst C zeigen und die 2 € je Monatsrate erklären. „Beide Varianten“ und „6 % simulieren“ wählen. „Kosten präsentieren“ öffnen und den direkten Abzug vom entgangenen Ertrag unterscheiden. Im Verlauf „Ohne interne Kosten“ einschalten. Über „Zurück zur Beratung“ und „Zurücksetzen“ wieder die ursprünglichen 35.280 € bei B zeigen. Für die schriftliche Ausarbeitung eignen sich die kontrollierte Änderung genau einer Annahme und die Trennung von Berechnung, Freigabe und Darstellung.

## Dateien und Urheberschaft

- Backend in `backend/scenarios.py`, `backend/retirement/whatif.py`, `report.py` und `pdf.py`.
- Frontend in `frontend/src/Retirement.jsx`, `RetirementParts.jsx`, `VorsorgeReport.jsx`, `VorsorgeReport.css`, `VorsorgeSimulation.jsx` und `useReport.js`.
- Tests in `backend/tests/test_reports.py`, `frontend/tests/report.test.js` und `frontend/tests/retirement_demo.py`.
- Dokumentation in README, PROJECT, ROADMAP, CHANGELOG, PROJEKTTAGEBUCH, [ABNAHME-008.2d](../../ABNAHME-008.2d.md) und diesem Bericht.

Artur lieferte Auftrag, fachliche Abgrenzung, Kontrollwerte und erste Abnahmefrage. Codex analysierte den lokalen Stand, erstellte die Sicherung, implementierte und prüfte die Änderungen und erstellte die Dokumentation. Quellen sind der Auftragsverlauf, die Berichte 008.2a–c, die lokalen Testläufe und deren Ausgaben. Für Marius ist in diesem Schritt kein eigener Beitrag belegt. Keine neue Abstimmung zu 009/010. Artur hat am 29.12.2026 im Chat entschieden, die persönliche Abnahme von 008.2d zu überspringen. Arturs Prüfung von 008.2c und die Prüfungen von Marius bleiben offen. 92 bestätigte Schritte unverändert. Keine Veröffentlichung und kein zusätzlicher Commit.

## 29.12.2026 · Wiederholungsprüfung für die gemeinsame Veröffentlichung

Artur beauftragte die Vorbereitung des gemeinsamen Commits. Codex prüfte den unveröffentlichten Arbeitsstand beider Aufträge im Feature-Worktree. Neben der Dokumentation wurden nur Leerzeichen am Zeilenende in diesem Bericht und auf einer Leerzeile in `frontend/src/VorsorgeReport.jsx` bereinigt. Der anschließende Frontend-Lauf ergab dasselbe JavaScript-Bündel mit identischer SHA-256-Prüfsumme.

| Bereich | Ergebnis des aktuellen Laufs |
| --- | --- |
| Python | Vorhandene virtuelle Umgebung des Hauptprojekts, 149/149 Tests in 85,45 Sekunden. Abhängigkeiten laut pip intakt. |
| Datenbank | Vier isolierte Ausgangszustände aus leerer Datenbank, main, Versicherungsspiegel und Rechenkern. Alle bisherigen Zeilen erhalten, erneute Initialisierung stabil. 17 Tabellen, 28 Fremdschlüssel und 43 API-Methoden/Pfade. |
| React | 37/37 Tests, Lint und Produktionsbuild erfolgreich, auch nach Bereinigung der Leerzeichen. |
| Docker | Beide Konfigurationen mit beiden Befehlsvarianten validiert. Neue Testprojekte mit getrennten Volumes. Demo auf 127.0.0.1:8097 und regulärer Start auf 127.0.0.1:8098. Vier gesunde Dienste. Start und Status jeweils HTTP 200, Schnelllogin nur in der Demo 200, regulär 404. pip in beiden Backends ohne Abhängigkeitsfehler bei deaktiviertem Cache. |
| Persistenz | SQLite-Integrität und Prüfsummen von sieben fiktiven Kunden und drei Vergleichsversionen vor und nach Neustart des Demo-Backends identisch. Nur die beiden Prüfprojekte gestoppt, Volumes erhalten. |
| Browser | Alle drei Edge-Skripte aus frontend/tests bestanden. Versicherung, Akte, Berechtigungen, Vergleich, Desktop- und Mobilformat sowie Zurücksetzen nach verzögerter Antwort geprüft. Im Vorsorgelauf nur die erwartete Sitzungsabfrage vor Anmeldung mit HTTP 401. |
| Ausgaben | A, B, C, Live-D, Zusatzszenario D und fünf Varianten in Übersicht, Präsentation und PDF auf die erwarteten Werte geprüft. Sechs Vorsorge-PDFs mit 47 Seiten ohne internen Prüfvermerk. E im Browser geprüft. Die visuelle Seitenprüfung stammt vom 28.12. |

**Versionsverwaltung.** GitHub meldete über die API zwei offene PRs gegen main, jeweils ohne Reviews und ohne gemeldete CI-Prüfläufe. PR #1 ist ein Entwurf, PR #2 prüfbereit. Beide wurden als konfliktfrei gemeldet. Die veröffentlichten Spitzen waren main `02d28be`, Versicherungsspiegel `e679c50`, Rechenkern `82b35e8` und Integration `97d8ded`. Keine neuen veröffentlichten Beiträge von Marius sichtbar. Lokale Arbeit anderer Personen ist über GitHub nicht feststellbar.

Der lokale Ausgangscommit ist identisch mit PR #2. Main ist drei Commits dahinter und hat keine eigenen neueren Commits. Von den 25 vorgesehenen Dateien wurden zehn bereits in der Integration gegenüber main verändert. Es liegt keine divergierende Bearbeitung vor. Ein unmittelbarer Vergleich mit main würde auch die Vorarbeiten aus PR #2 enthalten. Solange PR #2 offen ist, seine Spitze als Vergleichsbasis verwenden. Vor einem späteren PR gegen main die gemeinsame Historie, insbesondere nach Squash oder Rebase, und die Änderungen an Szenariorouten, Vergleichseditor, Integrationstests und gemeinsamen Dokumenten erneut prüfen. Keine Konfliktauflösung oder Zusammenführung durchgeführt.

**Abnahme und Seminar.** Persönliche Abnahme von 008.2d auf Arturs Wunsch übersprungen, 008.2c und die Prüfungen von Marius offen. Unverändert 92 persönliche Schritte. Artur kann am 21.01.2027 in seinen acht Minuten die Fälle C und D samt PDF zeigen. Für die 5–10 Seiten je Person die jeweilige Kapitelautorenschaft sowie Eigenleistung, KI-Unterstützung und Grenzen der Prüfungen ausweisen. Die vollständige ZIP-Abgabe bis 28.02.2027 um 23:59 Uhr und ein Test aus dem frisch entpackten Abgabestand stehen separat aus.
