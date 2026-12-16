# Persönliche Abnahme · 008 Kundenberatung und Beratungshistorie

**Artur hat Auftrag 008 am 16.12.2026 persönlich abgenommen.** Er meldete 16 von 16 bestandenen Prüfungen und keine Verbesserungswünsche. Marius’ persönliche Abnahme steht aus.

| Bereich | Artur | Marius |
| --- | --- | --- |
| Kundenberatung | 6/6 bestanden | offen |
| Beratungshistorie | 5/5 bestanden | offen |
| Sicherheit und Integration | 5/5 bestanden | offen |
| Gesamt | 16/16 bestanden | offen |

Quelle ist Arturs Abnahmemeldung vom 16.12.2026. Die Ergebnisse sind je Bereich belegt. Der ursprüngliche Prüfplan unten enthält zusätzliche Details. Eine Einzelbestätigung aller Teilschritte liegt nicht vor.

**Versionskonflikte.** Der Backend-Test in `backend/tests/test_history.py` bestätigt die Zurückweisung einer veralteten Revision mit HTTP 409. Artur hat das Zwei-Fenster-Szenario aus Schritt 5 nicht ausdrücklich persönlich abgenommen. Es zählt nicht als zusätzliche manuelle Prüfung.

## Prüfplan für die weitere Abnahme

Die [isolierte Demo](README.md) starten. Auf [Port 8081](http://localhost:8081) als Artur für jede Prüfung eine eigene fiktive Akte anlegen. Nur erfundene Daten verwenden und keine Gesundheitsangaben eingeben. Keine bestehenden Kunden anderer Testläufe übertragen. Marius’ Ergebnis je Schritt als „bestanden“, „Fehler“ oder „offen“ notieren.

| Nr. | Ablauf und Soll-Ergebnis | Marius |
| --- | --- | --- |
| 1 | Akte öffnen. Übersicht, Stammdaten und Beratungshistorie sind nutzbar. Verträge, Finanzanalyse, Beratungsdokumentation und Aufgaben sind als geplant erkennbar. | offen |
| 2 | Erstgespräch starten. Das Ziel „Segelreise“ freigeben, die Erwartung „Kurze Wege“ und eine interne Notiz nicht freigeben. Abschließen. | offen |
| 3 | In der Akte eine Bestandsaufnahme als geplant anlegen. Datum, Anlass und angemeldeter Autor stimmen. Nur „Segelreise“ wird in die Wünsche übernommen. | offen |
| 4 | Alle Beratungsfelder einschließlich Sparte, offener Frage, interner Notiz und Folgetermin ausfüllen. Entwurf speichern und zur Historie zurückkehren. | offen |
| 5 | Den Entwurf über die Hauptnavigation fortsetzen. Eingaben sind erhalten. In zwei Fenstern denselben Stand öffnen. Erst im ersten, dann im zweiten ändern und speichern. Die veraltete Version darf nicht überschreiben. | offen |
| 6 | Empfehlung ohne Begründung abschließen. Die Anwendung fordert eine Korrektur. Mit Begründung und aktivierter Freigabe den Abschluss bestätigen. | offen |
| 7 | Detailansicht öffnen. Felder sind gesperrt. Das Erstgespräch blieb unverändert. | offen |
| 8 | Einen internen und einen freigegebenen Nachtrag schreiben. Nach erneutem Öffnen bleiben Text, Autor, Zeitpunkt und Reihenfolge sichtbar. Der Abschluss ist unverändert. | offen |
| 9 | Weitere Gespräche für Bedarfsanalyse, Ergebnisgespräch, Vertragsberatung, Jahresgespräch und Sonstiges anlegen. Mindestens einen Entwurf behalten, ein anderes Gespräch abbrechen. | offen |
| 10 | Unterschiedliche Gesprächstage verwenden. Neuere Termine erscheinen zuerst. Bei gleichem Termin steht der später angelegte Eintrag oben. | offen |
| 11 | Global nach Name, Nummer und Anlass suchen. Kunde, Art, Status, Von und Bis kombinieren. Beide Grenztage zählen. Zurücksetzen stellt die Liste wieder her. | offen |
| 12 | Historie in der Akte mit der globalen Auswahl vergleichen. Erstgespräch aus dem Verlauf öffnen und zur richtigen Akte zurückkehren. | offen |
| 13 | Mit dem Demo-Konto Marius vor der Übergabe suchen. Weder Akte noch Gespräch dürfen erscheinen. Der Admin sieht die Akte. | offen |
| 14 | Als Admin die eigene Testakte an Marius übergeben. Artur verliert Zugriff. Marius sieht den ursprünglichen Autor, freigegebene Abschlüsse und freigegebene Nachträge, keine internen Notizen, privaten Nachträge oder fremden Entwürfe. | offen |
| 15 | Akte archivieren. Der Verlauf bleibt lesbar, neue Beratungen und Nachträge sind gesperrt. Danach reaktivieren. | offen |
| 16 | Schmale und breite Browserfenster prüfen. Filter, Formular, Zeitleiste und Dialogaktionen bleiben erreichbar. Dashboard-Zahl mit der ungefilterten eigenen Historie vergleichen. | offen |

## Rückmeldung

| Person | Datum und getesteter Stand | Browser und Breite | Ergebnis und Abweichungen |
| --- | --- | --- | --- |
| Artur | 16.12.2026 · Auftrag 008 | nicht angegeben | 16/16 bestanden, keine Verbesserungswünsche |
| Marius | offen | offen | offen |

Bei Abweichungen Prüfschritt, Soll, Ist und Wiederholbarkeit festhalten. Persönliche Ergebnisse erst nach Rückmeldung als Nachtrag ins Projekttagebuch übernehmen.
