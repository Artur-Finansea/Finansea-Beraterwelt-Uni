# 008.2a · Unabhängige mathematische Referenzfälle

**Prüfstand 19.12.2026 · Modell 008.2a-1 · [Entwicklungsbericht](Artur.md)**

Alle Zahlen sind synthetische Prüfdaten. Keine Tarife, Marktprognosen oder empfohlenen Werte. Sofern nicht anders angegeben sind Kosten, Dynamik, Anfangskapital, Einmalgeld, Zuzahlungen, Inflation und Rendite ausdrücklich null. Beträge in EUR. Sparraten sind nachschüssig. Die Beispiele mit Monatsfaktor 1,01 verwenden die exakte effektive Jahresrate `1,01^12 − 1`.

Die [Referenztests](../../backend/tests/test_retirement_reference.py) tragen die IDs R01 bis R20 im Funktionsnamen. R13 ist in zwei Tests unterteilt. Im abschließenden Lauf bestanden alle 21 Referenztests und 51 [Zusatzprüfungen](../../backend/tests/test_retirement_limits.py). Es gibt bislang keine persönliche Abnahme von 008.2a.

## Sollwerte

| ID | Eingabe | Unabhängige Herleitung und Erwartung |
| --- | --- | --- |
| R01 | 100 gegenüber 125 monatlich, 30 Jahre | 360 Raten ergeben 36.000 und 45.000. Warnung vorab über 9.000 Mehrbeitrag, relativ 25 % zu A. Nach Bestätigung jeweils 0 Gewinn und 0 % Rendite. |
| R02 | Einmalig 1.000, 5 % jährlich, 24 Monate | `1.000 × 1,05² = 1.102,50`. Ende Jahr 1 genau 1.050. |
| R03 | Einmalig 1.000, −10 % jährlich, 24 Monate | `1.000 × 0,9² = 810`. Verlust 190. Jahresrendite −10 %. |
| R04 | 100 monatlich für 12 Monate, Monatsfaktor 1,01 | Geometrische Reihe `100 × (1,01^12 − 1) / 0,01` ergibt 1.268,25. Vorschüssig zusätzlich Faktor 1,01, also 1.280,93. |
| R05 | 100 monatlich, 5 % Dynamik, 36 Monate | 12 × (100 + 105 + 110,25) = 3.783. Monat 12 noch 100, Monat 13 bereits 105. |
| R06 | 12 × 100, 4 × 300, 2 × 600 oder 1 × 1.200 | Bei 0 % jeweils 1.200 im Jahr. Unterschiedliche Fälligkeiten kennzeichnen. Bei Monatsfaktor 1,01 ergeben vier Quartalsraten `300 × (1,01^9 + 1,01^6 + 1,01³ + 1) = 1.255,65`. |
| R07 | 100 monatlich für 12 von 24 Monaten, 250 Zuzahlung am Ende von Monat 18 ausdrücklich erlaubt | 1.450 am Ende. Monate 13–24 ohne Regelbeitrag. Zuzahlung exakt einmal. |
| R08 | 100 monatlich, 60 Monate, Alpha 2,5 %, maximale Bewertung 24 Monate, Verteilung 12 Monate | Basis 2.400, Kosten 60, Monate 1–12 jeweils 5, danach 0. Vertragswert 5.940. |
| R09 | Fester Abschlussbetrag 10 über drei Monate, 100 Beitrag pro Monat | Kosten 3,34 + 3,33 + 3,33. Endwert 290. Sofortige Belastung ohne Deckung führt zum Fehler. |
| R10 | Anfangskapital 1.000, Gamma 1,2 % nominal pro Jahr, 12 Monate | `1.000 × (1 − 0,012/12)^12 = 988,07`. Modellkosten 11,93 bei interner Rechnung ohne Cent-Rundung. |
| R11 | 100 Regelbeitrag mit 2 % Beta und 200 Einmalgeld mit 1 % Kosten im selben Monat | Beide Kosten jeweils 2, Endwert 296. Zuvor vorhandenes Kapital bleibt von diesen Abzügen unberührt. |
| R12 | Kaufbudget 105, Aufschlag 5 % auf Nettoinventarwert | 105 / 1,05 = 100 investiert. Bei alternativem Abzug vom Bruttobudget ergeben sich 99,75. Beide Regeln gleichzeitig sperren. |
| R13 | 1.000 Einmalgeld, zusätzlich 50 extern bei Start, 1.100 Ablauf nach einem Jahr | Aufwand 1.050, Kundenertrag 50. Jahresrendite `1.100 / 1.050 − 1 = 4,7619 %`. Keine weitere Minderung der 1.100. |
| R14 | 1.000 Einmalgeld, Honorar 120 vollständig finanziert mit zwölf externen Zahlungen zu 11 | Aufwand 1.132, davon Honorar 120 und Finanzierung 12. Endkapital 1.000. Kein zusätzlicher Kundenabfluss von 120. |
| R15 | R02 mit 2 % Inflation jährlich | `1.102,50 / 1,02² = 1.059,69` Kaufkraft des Endkapitals. Nominalwert bleibt unverändert. |
| R16 | Zwei bis auf die Bezeichnung gleiche Varianten | Identische Buchungen, Kosten, Renditen und Jahresstände. Absolute Differenz 0, prozentual 0 bei positiver Referenz. |
| R17 | Bestandswert 2.000, neue Einmalzahlung 500, weitere 12 × 100 | Neue Einzahlungen 1.700, wirtschaftlicher Einsatz 3.700, Endkapital 3.700. Kein erneuter Abzug bereits beglichener Kosten. |
| R18 | 1.000 Einmalgeld, 2 fixe Kaufkosten, jährliche Stückkosten 12 zum Jahresende, monatlich 3 externe Betreuung, 12 Monate | Vertrag 986, Kundenaufwand 1.036, explizite Gesamtkosten 50, Kundenertrag −50. |
| R19 | Anfangsbestand 1.000, im selben Monat Gamma und laufende Fondskosten jeweils 0,1 % monatlich auf denselben Bestand | Zwei Abzüge zu je 1. Endstand 998. Wird die Fondsgebühr bereits in der Rendite berücksichtigt, zusätzlichen Abzug ablehnen. |
| R20 | Zahlungsfolge −100, +230, −132 zu drei aufeinanderfolgenden Monatsgrenzen als isolierter Renditetest | Zwei mögliche Monatszinsen 10 % und 20 %. Keine eindeutige Rendite melden. Nur Nullzahlungen oder nur Auszahlungen liefern ebenfalls keine eindeutige Rendite. |

## Fehlersituationen und Integration

- **Eingaben.** Nullmonate, negative Zahlbeträge, `D > T`, nicht ganzzahlige Monatsangaben, ungültige Einheiten, NaN, Unendlich und Jahresraten ≤ −100 % ablehnen. Nullrate mit vorhandener Einmalanlage erlauben. `D = 0` ohne Regelbeitrag ist zulässig. Rundungsgrenze 1,005 → 1,01 und −1,005 → −1,01 bei abschließender Geldausgabe.
- **Unvollständige Informationen.** Unbekannte Gamma-Kosten und belegte Nullkosten unterscheiden. Bei fehlender Basis keinen vollständigen Endwert ausgeben. Bei null als Referenzwert keinen Prozentunterschied bilden. Bei zu geringem Kapital die erste nicht gedeckte Buchung nennen.
- **Vergleich.** Jeweils nur ein Merkmal gegenüber A ändern, einschließlich Garantiequote, Dynamik, Zahlungsdauer, Rendite, Honorar, Zuzahlungszeitpunkt oder Steuerannahme. Prüfen, ob die Abweichung vor dem Rechnen sichtbar ist und eine geänderte Eingabe die alte Bestätigung entwertet. Eine Bestätigung darf keine unzulässigen Daten heilen.
- **Versicherungsspiegel.** Nur explizite Übernahme aus einer erlaubten Version. Jahresersparnis 48 → Monatsvorschlag 4. Keine Übernahme bei unbekannter Differenz oder Mehrkosten. Bei 10 Jahresersparnis sind 0,83 monatlich nur 9,96 im Jahr. Rundungsabweichung 0,04 sichtbar machen.
- **Sicherheit und Wiederholbarkeit.** Fremde Akte, geänderter Berater, fehlende Freigabe und veraltete Revision ablehnen. Historische Ergebnisse nach Modelländerung unverändert lesen. Gleiche Eingaben und Modellversion liefern dieselben Beträge. Serien unveränderter Versicherungsjahre müssen die Saldenidentität erfüllen.
- **Spätere Oberfläche.** Serverseitige Monatswerte mit Jahressummen und Kundendarstellung abgleichen. Prüfen, ob externe Honorare, fehlende Kosten und unterschiedliche Zahlungspläne sichtbar bleiben. Nur fiktive Daten.

## Unabhängiger Prüfweg und tatsächlicher Stand

Die späteren Sollwerte werden als feste Beispiele mit Einheiten und Fälligkeiten hinterlegt. Die prüfende Person rechnet ausgewählte Fälle mit Handformeln oder in einer separaten Tabellenkalkulation mit [ZW](https://support.microsoft.com/de-de/excel/functions/fv-function) und [IKV](https://support.microsoft.com/de-de/excel/functions/irr-function) nach. Keine Hilfsfunktion des zu testenden Kerns darf Sollwerte liefern. Centbeträge nach festgelegter Rundung exakt vergleichen. Renditen vor Anzeige über Kapitalwertrest und Zinstoleranz prüfen.

In der Konzeptphase am 19.12. wurden die Zahlen aus R01, R02, R04, R05, R06 (Quartalsfall), R10, R13 und R15 mit unabhängigen Dezimalrechnungen kontrolliert. Für R04 und R06 wurden die einzeln aufgezinst summierten Raten gegengeprüft. Die späteren automatisierten Läufe gegen den Rechenkern sind davon getrennt. Es wurde kein Tabellenkalkulationstest ausgeführt.

## Ergänzungen aus Arturs Freigabe und tatsächliche Testabdeckung

| Fall | Ergänzende feste Erwartung |
| --- | --- |
| R01 | Vor Bestätigung keine Ergebnisfreigabe. Jede geänderte Variante erfordert eine neue Prüfung. |
| R06 | Bei nur einer Jahresrate am letzten Termin und identischer Auszahlung sind alle saldierten Zahlungen null. Rendite unbestimmt. |
| R09 | T und D jeweils drei Monate. Sofortige ungedeckte Belastung meldet Monat 1, Regel A und 10 € Fehlbetrag. |
| R13a und R13b | Vorgegebene Zahlungsreihe und vollständige Simulation mit 10 % Marktrendite ergeben jeweils 4,7619 % Kundenrendite. Bei 0 % Marktrendite sind es −4,7619 %. |
| R14 | Bei zwölf Monatsendraten zu 11 € enthält der letzte Zahlungsstrom 989 €. Effektive Kundenrendite −12,4300 %. |
| R16 | R04 nachschüssig unter zwei Namen, identische Buchungen, Kosten, Jahreswerte und Renditen. |
| R19 | Bei 100.000 € exakt zweimal 100 € abziehen. Endwert 99.800,00 €. Eine sequenzielle Rechnung mit 99.800,10 € wäre falsch. |
| R20 | Die doppelte Nullstelle von −100, +200, −100 bei Monatszins 0 separat kennzeichnen. Keine Auswahl einer eindeutigen Rendite. Leere und gleichgerichtete Reihen sowie nicht unterstützte Vorzeichenfolgen getrennt prüfen. |

**Budget und Zahlungszeit.** Zwölfmal 100 € gegenüber denselben Beiträgen plus 120 € externem Starthonorar ergibt eine Aufwandsdifferenz von 120 €. Zwölfmal 90 € und 120 € Starthonorar ergeben wieder 1.200 € Gesamtaufwand. Die unterschiedlichen Zahlungstermine und Sparbeiträge bleiben sichtbar.

**Monatskontrolle.** Aus 100 € früh bleiben nach 2 % Eintrittskosten 98 €. Bei Faktor 1,01 entstehen 98,98 €. Gamma beträgt davon 0,09898 €. Mit weiteren 98 € netto am Ende und 5 € Endkosten ergibt sich exakt 191,88102 €. Die Anzeige beträgt 191,88 €.

**Wechsel und Restschuld.** Der Test zum Bestandswechsel zeigt 2.000 € Ausgangskapital, 1.800 € Übertragung und 200 € einmaligen Abzug. Bei ungeklärtem Ablösebetrag sind Kundenertrag und Kundenrendite nicht verfügbar. Im Test mit geklärter Ablösung ergibt sich am letzten Termin 1.200 − 100 − 110 = 990 €.

Weitere Prüfungen umfassen Begrenzung der Eingaben vor der Berechnung, 1.200 Monate, Teiljahre, Gebührenzyklen, überlappende Regeln, Unterdeckung, unbekannte Preise, nominale und effektive Kosten, explizite Buchungsrundung, Deflation sowie einen absichtlich veränderten Decimal-Kontext.
