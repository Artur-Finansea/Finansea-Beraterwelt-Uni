# Persönliche Abnahme · Auftrag 007

**Artur hat Auftrag 007 am 15.12.2026 persönlich abgenommen. Alle 15 Prüfungen bestanden.** Er gab keine Verbesserungswünsche an. Marius’ persönliche Abnahme steht aus.

## Persönliche Prüfergebnisse

Quelle ist Arturs Abnahmemeldung vom 15.12.2026. Die Angaben zum Vollbild gelten für seinen normalen Browser. Fabrikat und Version wurden nicht genannt.

| Nr. | Bereich | Prüfung | Artur | Marius |
| --- | --- | --- | --- | --- |
| 1 | Gesprächsführung | Erstgespräch aus der Kundenakte starten | bestanden | offen |
| 2 | Gesprächsführung | Alle zehn Gesprächsabschnitte erreichen | bestanden | offen |
| 3 | Gesprächsführung | Frei zwischen Abschnitten navigieren | bestanden | offen |
| 4 | Gesprächsführung | Automatische Zwischenspeicherung | bestanden | offen |
| 5 | Gesprächsführung | Gespräch unterbrechen und fortsetzen | bestanden | offen |
| 6 | Inhalt und Berechnungen | Haushaltsrechnung nachvollziehen | bestanden | offen |
| 7 | Inhalt und Berechnungen | Dynamische Einkommensberechnungen und Diagramme | bestanden | offen |
| 8 | Inhalt und Berechnungen | Renten- und Inflationsrechnung nachvollziehen | bestanden | offen |
| 9 | Inhalt und Berechnungen | Interaktives Finanzhaus | bestanden | offen |
| 10 | Inhalt und Berechnungen | Ziele und Erwartungen in die Zusammenfassung übernehmen | bestanden | offen |
| 11 | Präsentation und Abschluss | Kundenansicht ohne interne Notizen | bestanden | offen |
| 12 | Präsentation und Abschluss | Nativer Vollbildmodus im normalen Browser | bestanden | offen |
| 13 | Präsentation und Abschluss | Unterlagencheckliste, Fristen und Folgetermin | bestanden | offen |
| 14 | Präsentation und Abschluss | Schreibschutz abgeschlossener Gespräche | bestanden | offen |
| 15 | Präsentation und Abschluss | Abgeschlossene Gespräche aus der Kundenakte erneut öffnen | bestanden | offen |

## Ergänzende Testszenarien für die Durchführung

Der ursprüngliche Testplan enthält zusätzliche Detailfälle, etwa zum Beraterwechsel und zum Abbruch. Die folgenden Nummern dienen der Durchführung. Arturs bestätigte Prüfpunkte stehen in der Ergebnistabelle oben.

### Vorbereitung

Die [Demo starten](README.md) und auf [Port 8081](http://localhost:8081) bei Bedarf die Seite neu laden. Für jeden Durchlauf eine eigene fiktive Akte anlegen, zum Beispiel „Mila Testfall“ und „Leon Testfall“. Mit dem Demo-Konto Artur beginnen. Die Rolle des angemeldeten Kontos ist unabhängig von der prüfenden Person. Ausschließlich erfundene Angaben verwenden. Keine Gesundheitsdaten eingeben.

In der Ergebnistabelle je Feld „bestanden“, „Fehler“ oder „offen“ eintragen. Zu Fehlern die Nummer, das beobachtete Verhalten und den Browser notieren. Bei fehlender Vollbildunterstützung die Fensteransicht prüfen und natives Vollbild gesondert offenlassen.

| Fall | Durchführung und erwartetes Ergebnis |
| --- | --- |
| 1 | Aktive Akte öffnen, Erstgespräch starten. Name, Nummer, Datum, Autor und Entwurf stimmen. |
| 2 | Direkt zu Ziele, dann zu Alltag springen. Erwartung „Klare Erklärungen“, Ziel „Segelreise“ und die interne Notiz „Nur intern“ speichern. Eingaben bleiben beim Wechsel erhalten. |
| 3 | Haushalt mit 3.000 € netto, 12 Zahlungen, 1.200 € Wohnen und 800 € Lebenshaltung erfassen. Überschuss 1.000 €. Bei 13 Zahlungen steigt er auf 1.250 €. Zurück auf 12 stellen. |
| 4 | 150.000 € Vermögen und 90.000 € Restschulden ergeben 60.000 € Nettovermögen. Der Haushaltsüberschuss bleibt gleich. |
| 5 | 79 % Ersatz ergeben 2.370 € und 630 € Lücke. 2.000 € gewünschter Schutz abzüglich 500 € Bestand ergeben 1.500 € offenen Wunsch. |
| 6 | 4.000 € brutto, 45 Beitragsjahre und 2.500 € Nettowunsch ergeben ca. 1.768,12 € Bruttorente und 731,88 € Mindestlücke im Modell. |
| 7 | 35 Jahre und 2,5 % ergeben 5.933,01 € nominal. Bei null Jahren bleibt der Wunschbetrag gleich. |
| 8 | Auf „Gespeichert“ warten, pausieren, abmelden und erneut anmelden. Entwurf in der Akte fortsetzen. Abschnitt, Zahlen und Notizen bleiben erhalten. |
| 9 | Im Finanzhaus alle vier Statuswerte auf verschiedene Themen verteilen. In der Zusammenfassung Bewertungen, Ziele und Erwartungen vergleichen. |
| 10 | Zusammenarbeit, vorhandene Absicherungen, offene Themen, Vereinbarung, Checkliste, Frist und Folgetermin erfassen. Abschluss am gleichen Kalendertag wie die Frist wird abgelehnt. Termin korrigieren. |
| 11 | Nur Ziele und Finanzhaus freigeben. Präsentation durchblättern. Keine Erwartungen, Zahlen, Notizen, Kundenliste oder Verwaltungsfunktionen sichtbar. Anschließend Erwartungen und Rechenwerte freigeben und Anzeige prüfen. |
| 12 | Vollbild in einem unterstützten Browser starten und beenden. Im eingeschränkten Browser Fensteransicht testen. |
| 13 | Abschließen, Bestätigung lesen und akzeptieren. Wieder öffnen. Antworten und Freigabe bleiben schreibgeschützt. |
| 14 | Zweites Gespräch als Entwurf behalten. Ein drittes ausdrücklich abbrechen. Status bleibt erhalten, nur der Entwurf lässt sich fortsetzen. |
| 15 | Als Admin ausschließlich die eigens angelegte Testakte an Marius übergeben. Artur verliert die Akte. Marius sieht nur freigegebene Abschlussinhalte mit ursprünglichem Autor, keine internen Notizen, fremden Entwürfe oder Abbrüche. |

## Rückmeldung

| Person | Datum und getesteter Stand | Browser | Ergebnis | Abweichungen und Entscheidung |
| --- | --- | --- | --- | --- |
| Artur | 15.12.2026 · Auftrag 007 | Normaler Browser | 15/15 bestanden | Abgenommen, keine Verbesserungswünsche |
| Marius | offen | offen | offen | offen |

Nach persönlicher Rückmeldung die Ergebnisse mit Datum und Quelle im Projekttagebuch ergänzen. Keine Kundendaten oder Bildschirmfotos aus einem echten Beratungsgespräch übernehmen.
