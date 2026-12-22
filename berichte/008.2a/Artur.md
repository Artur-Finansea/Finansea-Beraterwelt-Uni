# 008.2a · Rechenkern für den Altersvorsorgevergleich

**Entwicklungsbericht · Artur · 19.12.2026 · Modell 008.2a-1**
Projekt Finansea-Beraterwelt-Uni · [Referenzfälle](Referenzfaelle.md) · [Roadmap](../../ROADMAP.md)

## Freigabe und Abgrenzung

Artur hat im Folgeauftrag vom 19.12.2026 die Modellentscheidungen und ergänzenden Referenzfälle freigegeben. Die Integration von 008.1 ist für den eigenständigen Rechenkern keine Startbedingung mehr. [PR #1](https://github.com/Artur-Finansea/Finansea-Beraterwelt-Uni/pull/1) bleibt der gemeinsamen Prüfung vorbehalten. Die ursprüngliche Konzeptphase ist in den Abschnitten 1 bis 11 dokumentiert. Für den umgesetzten Umfang gelten die nachfolgenden Entwicklungsnachweise ab Abschnitt 12.

Der eigene Worktree basiert auf `origin/main` bei `02d28be3b97e5cb9442dff96eee167298260feaf`. Branch `feature/altersvorsorge-rechenkern`. Sieben Dateien außerhalb des bisherigen Arbeitsordners gesichert und einzeln per SHA-256 verglichen. Nur die beiden Konzeptdateien zu 008.2a wurden übernommen. Keine neue Abhängigkeit im Rechenkern.

## 1. Welche Frage beantwortet der Vergleich?

Wie viel Kapital steht zum gewählten Ablauf vor Steuern zur Verfügung, wie viel hat der Kunde dafür aufgewendet und welche Zahlungsströme erklären den Unterschied? Der Kunde soll von einer Kennzahl bis zur einzelnen Monatsbuchung zurückgehen können.

**Einstiegsfall für die Präsentation.** A zahlt monatlich 100 €, B zahlt 125 €. Bei 30 Jahren ohne Dynamik ergeben sich 36.000 € und 45.000 € Einzahlungen. Schon ohne Rendite und Kosten liegt B um 9.000 € vorn. Dieser Abstand entsteht vollständig durch Mehrzahlungen. Im nächsten Schritt beide Raten angleichen, dann genau eine Kostenregel ändern und ihre Wirkung zeigen. Das Ergebnis enthält weder Rangliste noch automatische Empfehlung.

Artur hat HonorarKonzept als funktionales Vorbild benannt. Der [historische Modellvergleich von HonorarKonzept, August 2016, S. 34](https://partnernet.honorarkonzept.de/files/Intranet/Service/Vertriebsunterstuetzung/Konzepte/Muster-Beratermappe_Ralph-Emonts_Stand%20August%202016.pdf#page=34) veranschaulicht Produktvergleich und gesondertes Honorar. Die nachfolgenden Formeln sind eigene Modellvorschläge für das Uni-Projekt. Sie behaupten keine Übereinstimmung mit einem aktuellen Anbieterrechner. Es werden keine Tarifwerte übernommen.

## 2. Fachliche Struktur

Ein Szenario beschreibt genau eine Kombination aus Produkt, Zahlungsplan, Marktszenario und Kostenregeln. Mehrere Szenarien bilden einen Vergleich mit ausdrücklich gewählter Referenz A. Für jedes gibt es einen eigenen unveränderlichen Eingabestand. Alle Vergleiche verwenden EUR und einen gemeinsamen Bewertungsstichtag, sofern nicht ausdrücklich als abweichend markiert.

| Dimension | Ausprägungen und Konsequenz |
| --- | --- |
| Produkthülle | Rentenversicherung oder Depot. Ein ETF-Sparplan ist eine Zahlungsform im Depot. |
| Vergütung | Brutto, netto oder individuell dokumentiert. Das Etikett erzeugt keine Kostenwerte. Beispielsweise kann eine fondsgebundene Police brutto oder netto sein. |
| Anlage | Fondsgebunden oder ETF. Klassische und hybride Produkte erhalten später eigene Regeln für Überschüsse, Aufteilung und Garantien. Ohne diese Regeln keine garantierte Ablaufleistung darstellen. |
| Bestand | Neuabschluss oder Fortführung. Bei Fortführung nur ab Stichtag rechnen. Aktuellen Wert, Restlaufzeit, nächste Fälligkeit, nächsten Dynamiktermin und noch fällige Kosten belegen. Frühere Beiträge und bereits bezahlte Abschlusskosten getrennt dokumentieren. |
| Garantien und Risiken | Quote, Bezugsgröße, Termin und Quelle erfassen. Gleiche Quoten auf verschiedene Bezugsgrößen sind nicht gleichwertig. Keine rechnerische Untergrenze ohne validiertes Modell. Unbekannte Risikoanteile als Datenlücke markieren. |

Für eine Alternative mit Auflösung eines bestehenden Vertrags müssen Vertragswert, tatsächlich verfügbarer Übertragungswert und etwaige Abzüge getrennt belegt werden. Eine bloße Fortführungsrechnung liefert keine Aussage über die Vorteilhaftigkeit einer Kündigung.

## 3. Zeitachse und Eingaben

- `T` ist die Laufzeit in ganzen Monaten, `D` die Beitragszahlungsdauer mit `0 ≤ D ≤ T`. `T > 0`. Der Start liegt bei `t = 0`, das Ende bei `t = T`. Das erste Versicherungsjahr umfasst die Monate 1 bis 12. Ein letztes Teiljahr wird separat ausgewiesen.
- `K₀` bezeichnet vorhandenes Kapital unmittelbar **vor** den neuen Buchungen. `E` ist frisches Einmalgeld am Start. Beide Größen getrennt erfassen. Wer vorhandenes Kapital übernimmt, darf denselben Betrag nicht erneut als Einzahlung angeben.
- `P` ist der Betrag je Fälligkeit. Das Intervall `h` beträgt 1, 3, 6 oder 12 Monate. Für das Grundmodell fallen gleich große Raten am Periodenende an. Eine vorschüssige Variante verschiebt die Zahlung an den Periodenanfang. Die Fälligkeit steht sichtbar im Ergebnis.
- Für volle Zahlungsperioden `j = 0,…,D/h − 1` gilt `Pⱼ = Cent(P × (1 + d)^floor(jh/12))`. `d` ist die jährliche Dynamik zum Beginn des nächsten Versicherungsjahrs. Zahlungszeitpunkt `jh` bei Vorschuss oder `(j+1)h` bei Nachschuss. Der im Monat 12 fällige nachschüssige Beitrag gehört noch zum ersten Jahr. Die erste Erhöhung erfolgt für die nächste Periode. Keine automatische Dynamik auf Einmalgeld, Zuzahlungen oder Honorare.
- Keine stillschweigende Kürzung bei unvollständiger Zahlungsperiode. Bei `D mod h ≠ 0` oder abweichendem Bestandsrhythmus ist ein expliziter Fälligkeitsplan erforderlich. Zuzahlungen tragen ID, Monat, Betrag und Zeitpunkt. Auch nach Ende der Regelbeiträge sind sie nur bei ausdrücklich vereinbarter Zulässigkeit möglich.
- `r` und `π` sind konstante effektive Jahresraten für Marktentwicklung und Inflation. Jeweils größer als −100 %. Monatsfaktoren `q = (1 + r)^(1/12)` und `p = (1 + π)^(1/12)`. Eine effektive Jahresrate wird nicht einfach durch zwölf geteilt. Negative Wertentwicklung und Deflation bleiben zulässig. Keine vorbelegten Marktprognosen.

Die Unterscheidung zwischen Anfang und Ende einer Zahlungsperiode lässt sich unabhängig mit [Microsoft ZW](https://support.microsoft.com/de-de/excel/functions/fv-function) prüfen. Die Fälligkeit ist eine Projektannahme und muss zum Beleg passen.

## 4. Kostenkatalog und Schutz vor Doppelzählung

Jede Regel erhält eine ID, Kostenart, Betrag oder Satz mit Einheit, Bemessungsgrundlage, Zahlungsort (Vertrag oder extern), Buchungszeitpunkt, Gültigkeitsintervall, Dokument, Seite, Stand und enthaltene Teilkosten. Die Begriffe Alpha, Beta und Gamma sind hier Bezeichner des Projekts. Ihre genaue Berechnung muss aus den Unterlagen hervorgehen. Die [EU-Kostenkategorien in Anhang VI, Fassung vom 01.01.2023](https://eur-lex.europa.eu/legal-content/DE/TXT/PDF/?uri=CELEX%3A02017R0653-20230101#page=51) dienen als Orientierung für die Gliederung. Der Entwurf ist keine regulatorische Kostenberechnung.

| Position | Vorgeschlagene Regel und Zeitpunkt |
| --- | --- |
| Abschlusskosten Alpha | Bei belegter statischer Beitragssumme als Basis gilt `B = P × min(D, M) / h` für volle Perioden. `M` ist die maximale Bewertungsdauer in Monaten. Ohne Kappung explizit `M = D` wählen. `A = Cent(α × B)`. Bei anderer Basis die tatsächlich zu bewertenden Fälligkeiten auflisten. Dynamik, Zuzahlungen und Einmalgeld nur bei Beleg einbeziehen. |
| Verteilung Alpha | `L` Verteilungsmonate unabhängig von `M`. Bei `L > 0` zum Ende der Monate 1 bis L belasten. In Cent ganzzahlig teilen, die ersten Restmonate erhalten je einen Cent mehr. `L = 0` bedeutet nur bei ausdrücklich sofortiger Belastung Zahlung bei Start. Bei Restlaufzeit kürzer als Verteilung offenen Betrag separat ausweisen und Behandlung vor Abschluss klären. Keine automatische Beschleunigung. |
| Beta auf laufende Beiträge | Je Fälligkeit `β × Bruttorate` vor Anlage. Dynamisierte Beiträge ändern diese Basis. Nach Beitragsende entfällt Beta. |
| Verwaltung auf Einmalgeld und Zuzahlungen | Je Zufluss eigener belegter Satz auf den jeweiligen Bruttobetrag. Keine erneute Belastung auf `K₀`. |
| Ausgabeaufschlag | Wenn `a` auf den Nettoinventarwert aufgeschlagen wird und `B` das Kaufbudget ist, werden `B/(1+a)` angelegt. Differenz zum Budget ist der Aufschlag. Bei Abzug vom Bruttobudget gilt dagegen `B × a` als Abzug. Genau eine Variante je Kauf. |
| Transaktionskosten | Fester Betrag oder Prozentsatz des ausdrücklich definierten Handelsvolumens, nur bei tatsächlichem Modellkauf. Bei Kaufbudget als Basis vor Aufschlag belasten. Laufende fondsintern enthaltene Transaktionskosten separat kennzeichnen. |
| Kapitalabhängige Kosten Gamma | Basis im Grundmodell ist das Kapital nach Monatsrendite vor laufenden Abzügen. Bei nominalem Jahresabzug `γ/12` davon belasten. Bei effektivem jährlichem Kostenverlust `g` gilt stattdessen `1 − (1 − g)^(1/12)`. Abweichende Anfangs- oder Durchschnittsbestände benötigen eine explizite Regel. |
| Laufende Fondskosten | Wie Gamma mit eigener Basis und Satzkonvention, nur auf den investierten Fondsanteil. Bei Bruttomarktrendite explizit belasten. Bei bereits bereinigter Rendite als enthalten markieren. |
| Stückkosten | Jährlicher Festbetrag im belegten Fälligkeitsmonat oder über zwölf monatliche Teilbeträge mit Cent-Restausgleich. Keine doppelte Erfassung. Teiljahre nach belegter Regel. |
| Einmalhonorar | Extern bei Start oder intern aus Vertragsguthaben, nie beides. Bei Finanzierung gelten die tatsächlichen Kundenraten anstelle des finanzierten Anteils der Sofortzahlung. |
| Finanzierungskosten | Je Rate Tilgung, Zinsen und Gebühren trennen. Tilgung bezahlt das Honorar, nur Zinsen und Gebühren sind zusätzliche Finanzierungskosten. Offene Restschuld und Fälligkeiten nach Ablauf kennzeichnen. |
| Laufende Betreuung | Je Termin externer Festbetrag oder dokumentierter Satz auf eine definierte Basis. Bei Abzug im Vertrag als interne Kosten verbuchen. Bereits enthaltene Betreuung nicht erneut abziehen. |

**Finanzierungsbeispiel.** Ein Honorar von 120 € wird vollständig über zwölf Monatsraten zu 11 € finanziert. Kundenabfluss 132 €, darin 120 € Honorar und 12 € Finanzierung. Bei einer Einmalanlage von 1.000 € beträgt der Kundenaufwand 1.132 €. Der Vertragswert bei null Rendite und sonst null Kosten bleibt 1.000 €. Alle Beispielwerte sind synthetische Rechengrößen.

**Vollständigkeitsprüfung.** Jede anwendbare Position hat einen Zustand „beziffert“, „nachweislich null“, „enthalten in …“, „nicht anwendbar“ oder „unbekannt“. Ein Verweis auf enthaltene Kosten braucht eine Quelle und genau eine übergeordnete Buchung oder Renditebasis. Zirkel, doppelte Buchungen und überlappende Regeln derselben Kostenkomponente sind Fehler. Bei unbekanntem Preis keine Null als Ersatz. Unvollständige Angaben erlauben eine Teilübersicht und ausdrücklich gekennzeichnete Annahmeszenarien. Eine vollständige Kostensumme setzt vollständige, auflösbare Angaben voraus. Bei bereits in der Rendite enthaltenen, nicht isolierbaren Kosten bleibt die Summe expliziter Abzüge eine Teilsumme.

## 5. Monatsablauf und Rundung

Der folgende Ablauf ist ein Vorschlag für die Validierung. Die Reihenfolge wird mit der Modellversion gespeichert. Abweichende Tarifregeln erhalten später eigene geprüfte Varianten.

| Schritt für Monat m | Zeitpunkt | Wirkung |
| --- | --- | --- |
| 1 | Grenze m−1 | Kapital aus Vormonat übernehmen. Nur zu Beginn `K₀` ansetzen. Startgeld, vorschüssige Rate und frühe Zuzahlungen genau einmal erfassen. |
| 2 | Vor Anlage | Beitragsbezogene Kosten pro Zufluss, Kaufkosten und Ausgabeaufschlag abziehen. Sofortige interne Gebühren nach dokumentierter Fälligkeit buchen. Externe Zahlungen nur ins Kundenkonto. |
| 3 | Im Monat | Investierbares Kapital `U` mit `q` multiplizieren. Marktgewinn bzw. Verlust `G = U × (q − 1)`. |
| 4 | Ende vor später Einzahlung | Gamma und Fondskosten auf ihrer festgelegten Basis bestimmen. Bei identischer Basis beide auf `U × q` berechnen, damit die Reihenfolge die Beträge nicht verändert. |
| 5 | Grenze m | Nachschüssige Rate und späte Zuzahlungen nach ihren Eintrittskosten hinzufügen. Sie erhalten erstmals im Folgemonat Rendite. Fällige Alpha-Raten, Stückkosten und interne Betreuung abziehen. Externe Raten separat buchen. |
| 6 | Abschluss | Endbestand, Zahlungsströme, Kosten je ID und Saldenkontrolle festhalten. Am letzten Termin das Endkapital einmal als hypothetische Auszahlung für die Rendite erfassen. |

Mit `Nₐ` und `Nₑ` als Nettozuflüssen nach Eintrittskosten sowie `Fₐ` und `Fₑ` als sonstigen internen Anfangs- und Endkosten lautet die Kurzform:

`U = K_alt + Nₐ − Fₐ`

`K_neu = U × q − Gamma − Fondskosten + Nₑ − Fₑ`

Keine stille Unterdeckung. Wenn ein fälliger Abzug nicht gedeckt ist, Monat, Kostenregel und Fehlbetrag melden. Ohne belegte Stundungsregel keine Fortsetzung mit negativem Guthaben, automatischer Nachzahlung oder verdeckter Kürzung. Die Monatsgrenze m kann Endzahlung und nächste Anfangszahlung enthalten. Eindeutige Buchungs-IDs verhindern Doppelzählung.

**Dezimalregeln.** Geld als Dezimaltext in EUR, z. B. `"100.00"`, Prozentsätze als Dezimalbruch mit angegebener Bezugsperiode, z. B. `"0.05"`. Für die spätere Serverrechnung Python Decimal mit mindestens 34 signifikanten Stellen und zusätzlicher Präzision bei Wurzeln und Renditesuche vorsehen. Keine Umwandlung über binäre Gleitkommazahlen. Kundenbuchungen, dynamisierte Raten und feste Verteilungssummen auf Cent mit ROUND_HALF_UP. Anteilig entstehende Modellkosten und Guthaben intern ungerundet weiterführen, sofern keine belegte Centbuchung vorliegt. Ausgabe auf Cent, Renditen für die Anzeige auf vier Prozentnachkommastellen. Summen aus ungerundeten Werten bilden und sichtbare Rundungsdifferenzen ausweisen. Keine auf dem Bildschirm gerundeten Faktoren weiterverwenden.

## 6. Kennzahlen und Kontrollgleichungen

Für den Horizont bis T gelten folgende Definitionen. Eine Jahreszeile enthält Anfangsbestand, Zuflüsse, externe Zahlungen, jede interne Kostenart, Marktergebnis und Endbestand. Die letzte Jahreszeile muss mit der Ablaufleistung übereinstimmen.

| Kennzahl | Berechnung |
| --- | --- |
| Neue Einzahlungen `I` | `E + Σ Pⱼ + Σ Zuzahlungen`. Vorhandenes Vermögen `K₀` separat. |
| Kundenaufwand `W` | `I + externe Zahlungen X`. Externe Honorare einschließlich tatsächlich gezahlter Finanzierungsraten zählen einmal. Im Beitrag enthaltene Gebühren nicht zusätzlich aufschlagen. Wirtschaftlicher Einsatz einschließlich Altvermögen ist `K₀ + W`. |
| Kosten | Interne Abzüge `C` plus externe Honorare und Finanzierungsmehrkosten. Reine Darlehensauszahlung und Tilgung nicht zusätzlich zur Honorarposition zählen. Bei Restschuld bis T gezahlte Beträge und Restverpflichtung trennen. Entgangene Rendite ist keine weitere Gebührenbuchung. |
| Ablaufleistung vor Steuern | `K_T = K₀ + I + Σ G − C`. Bei Netto-Marktrendite ist `G` bereits um enthaltene Kosten bereinigt. |
| Ertrag nach Kosten | Im Vertrag `K_T − K₀ − I`. Aus Kundensicht bei vollständig beglichener Finanzierung `K_T − K₀ − W`. Bei ausstehender Schuld zusätzlich den belegten Ablösebetrag am Horizont berücksichtigen oder Nettokennzahl sperren. |
| Reales Endkapital | `K_T / (1 + π)^(T/12)` in Kaufkraft des Startmonats. Nominale Beiträge nicht direkt von realem Endkapital abziehen. |
| Unterschied B gegenüber A | Je Kennzahl `B − A`, relativ `100 × (B − A) / A` nur bei positiver Referenz. Bei null oder negativer Basis nur absolut ausgeben. Renditedifferenzen in Prozentpunkten. Keine pauschale Wertung. |

**Geldgewichtete effektive Jahresrendite.** Eine Reihe von T+1 Monatsgrenzen aus Kundensicht bilden, auch mit Nullmonaten. Am Start `−K₀` als gebundenes Vermögen ansetzen. Jede tatsächliche Einzahlung und externe Zahlung negativ zum jeweiligen Zeitpunkt buchen. Interne Kosten wirken über das verminderte Kapital. Am Ende `+K_T`, gegebenenfalls minus belegter Restschuld. Beim Bestandsvertrag ist dies eine Vorwärtsrendite ab Stichtag.

Den Monatszins `i > −1` suchen, für den `Σ CF_t / (1+i)^t = 0` gilt. Effektiv pro Jahr `(1+i)^12 − 1`. Die [IKV-Dokumentation von Microsoft](https://support.microsoft.com/de-de/excel/functions/irr-function) beschreibt die unabhängige Gegenrechnung für gleich lange Zeitintervalle. Kein taggenaues XIRR-Modell.

Für konventionelle Zahlungsströme mit einem Vorzeichenwechsel nach Zusammenfassung gleicher Zeitpunkte ein Intervall mit Vorzeichenwechsel des Kapitalwerts suchen, dann halbieren. Ziel sind ein absoluter Kapitalwertrest unter 0,005 € und eine Intervallbreite unter 10⁻¹² beim Jahreszins. Bei fehlendem Vorzeichenwechsel, mehreren möglichen Lösungen oder ausbleibender Konvergenz keine eindeutige Rendite ausgeben. Keine automatische Auswahl einer beliebigen Nullstelle. Bei sehr kurzen Zeiträumen die Annualisierung sichtbar kennzeichnen.

## 7. Warnungen und Entscheidung des Beraters

Vor der Simulation werden die Eingaben und daraus erzeugten Zahlungspläne verglichen. Jede Abweichung nennt Szenario, Feld, Werte, Einheit und Auswirkung. Vergleich von Betrag je Fälligkeit, Fälligkeitstagen im Monatsmodell, Jahres- und Gesamteinzahlungen. Gleiche Jahressummen bei unterschiedlichem Rhythmus bleiben zeitlich verschieden.

| Stufe | Beispiele | Reaktion |
| --- | --- | --- |
| Fehler | Ungültige Dauer, nicht endliche Werte, widersprüchliche Kosten, doppelte ID, Rendite ≤ −100 %, fremde Akte | Berechnung ablehnen. Keine Bestätigung kann den Fehler aufheben. |
| Datenlücke | Fehlender Preis, unklare Kostenbasis, fehlende Restschuld, nicht belegte Garantie | Betroffene Kennzahl sperren oder eindeutig als Teilrechnung ausweisen. Ergänzung oder dokumentierte hypothetische Variante erforderlich. |
| Bewusste Abweichung | Unterschiedliche Sparbeträge, Zahlweisen, Anfangswerte, Einmalzahlungen, Zuzahlungen, Laufzeiten, Dynamiken, Renditen, Inflation, Zahlungsdauern, Garantiequoten, Honorare oder Steuerannahmen | Vergleich zunächst anhalten. Nach ausdrücklicher Bestätigung die abweichenden Szenarien berechnen und dauerhaft kennzeichnen. |

Bestätigung je Hinweis mit Vergleichsversion, Eingabestand, tatsächlichem Nutzer, Zeitpunkt und Begründung speichern. Jede relevante Änderung macht sie ungültig. Eine ungleiche Laufzeit rechtfertigt keine Hochrechnung auf eine erfundene gemeinsame Dauer. Den gemeinsamen Stichtag optional zusätzlich aus vorhandenen Jahres- oder Monatsständen zeigen. Bei unterschiedlichen Steuerannahmen bleibt nur ein einheitlicher Vorsteuervergleich verfügbar. Keine Steuer- oder Verrentungswerte vortäuschen.

## 8. Technischer Entwurf

**Trennung der Verantwortlichkeiten.** 008.2a soll später als fachlicher Python-Kern zunächst ohne Flask, Datenbank oder React testbar sein. Der Server ist die maßgebliche Rechenstelle. Der Browser zeigt Eingaben, bestätigte Hinweise, Kurven und Monatsnachweise. Das bestehende illustrative Sparbeispiel aus 008.1 bleibt eigenständig.

| Geplantes Modul | Verantwortung |
| --- | --- |
| `inputs` und `schedule` | Einheiten prüfen, Fälligkeiten und Dynamik bestimmen, Bestandswerte abgrenzen |
| `costs` | Kostenbasis, enthaltene Kosten, Restausgleich, Zahlungsort und Honorarplan prüfen |
| `simulation` | Chronologisches Monatsprotokoll mit Zwischensalden und Buchungs-IDs erzeugen |
| `metrics` und `comparison` | Saldenkontrolle, Rendite, Kaufkraft, Unterschiede, Hinweise und Bestätigungsbedarf |
| Spätere Flask-Anbindung | Zugriffsprüfung, Quellenauflösung, Versionsspeicherung und JSON-Antworten |

**Vorgeschlagenes Datenmodell.** Zunächst fachliche Objekte. Für eine spätere Persistenz sind die folgenden Beziehungen denkbar. Noch keine Tabellen oder Migrationen anlegen.

- Vergleich mit ID, Kunden-ID, optionaler Gesprächs-ID derselben Akte, Ersteller, Stichtag, EUR, Referenzvariante, Bearbeitungsstatus und Revision.
- Vergleichsversion mit laufender Nummer, Autor, Zeitpunkt, Rechenmodellversion, Rundungsregel, Eingabestand, Warnungen und bestätigten Abweichungen. Bei Abschluss unveränderlich. Korrektur als neue Version mit Verweis auf die Quelle.
- Je Version mindestens zwei Varianten für den Vergleich, einzeln auch als Vorschau berechenbar. Produktdimensionen, Vertragsreferenz, Laufzeiten, Renditebasis, Garantien, Zahlungsplan, Kostenregeln und Belege je Variante. Geldwerte als Dezimaltext oder ganzzahlige Cent bei gebuchten Beträgen.
- Je Variante Monatszeilen und daraus abgeleitete Jahreswerte und Kennzahlen. Abgeschlossene Ergebnisse mit verwendeten Parametern einfrieren. Für Entwürfe genügt die reproduzierbare Vorschau. Keine privaten Freitexte, Gesundheitsdaten oder echten Kundendaten in der Rechnung.

**Vorgeschlagene Schnittstellen.** Unter `/api/customers/{cid}/scenarios` sind später eine Vorschau per POST auf `/preview`, die Anlage per POST am Basispfad, das Lesen einer Version per GET auf `/{id}/versions/{nr}` und eine revisionsgeschützte Änderung per PATCH auf `/{id}` denkbar. Diese Pfade sind noch nicht implementiert oder mit Marius vereinbart. Eingabe enthält Modellversion, Stichtag, Referenz, Varianten und Bestätigungen. Ausgabe enthält Status, Fehler und Warnungen mit Feldpfad, Werte je Variante, Kostenaufschlüsselung, Jahresverlauf, Saldenprüfung und Differenzen. Monatsdetails bei Bedarf abrufen.

Für jede Anfrage aktive Sitzung, Rolle, Aktenzuordnung, Gesprächs- und Quellenfreigaben prüfen. CSRF bei Schreibzugriffen und POST-Vorschau beibehalten. Archivierte Akten schreibschützen. Fremde Objekte nicht offenlegen. Bei veralteter Revision HTTP 409. Bei Beraterwechsel alte Berechtigungen entziehen. Nur explizit freigegebene Ergebnisse weitergeben. Bei paralleler Arbeit Routen, Registrierung, Navigation, Docker-Dateilisten und spätere additive Migrationen vorab abstimmen.

**Spätere Module.** Ein Steuermodul könnte nach separater Validierung die Zahlungsreihe, Einzahlungen und Ablaufwerte mit einer datierten Regelversion verarbeiten. Eine Verrentung benötigt zusätzlich einen belegten Rentenfaktor, seine Einheit, Beginn und Garantiebedingungen. Beide Ergebnisse bleiben zunächst „nicht berechnet“. 008.3 kann künftig eine ausdrücklich ausgewählte freigegebene Vergleichsversion referenzieren.

## 9. Integration mit 008.1 und Zusammenarbeit

Im geprüften `frontend/src/insuranceData.js` nimmt `savingsTransfer(view)` die monatliche Differenz `view.monthly[2]` und liefert nur bei Ersparnis Betrag, EUR und Zeitpunkt. Der Vergleich in `backend/insurance_math.py` berechnet den Monatswert aus der Jahresdifferenz. Der Handler `version` in `backend/insurance.py` prüft Berechtigung und Version. Die drei Werte des Browserhelfers allein belegen keine Quelle.

1. Berater wählt die Akte, ein zugängliches Konzept und eine konkrete Version. Vorschlag, Kundenentscheidung und tatsächliche Umsetzung sichtbar unterscheiden. Noch nicht realisierte Ersparnis als hypothetisch ausweisen.
2. Der Server prüft Kunden-ID, Berechtigung, Konzept-ID und Version, optional Gesprächs-ID und Vertragsrevision. Aus dem gespeicherten Stand die Beitragsdifferenz erneut ermitteln. Bei fehlendem Betrag oder Mehrkosten keine positive Sparrate anbieten.
3. Beispielsweise ergeben 48 € jährlich rechnerisch 4 € monatlich. Der Berater bestätigt Betrag und Zahlungsbeginn. Nur die laufende Ersparnis als Vorschlag übernehmen. Einmalige Kosten separat zeigen. Abweichungen durch Cent-Rundung sichtbar machen.
4. Übernommene Werte und Herkunft in der Vergleichsversion einfrieren. Spätere Änderungen am Versicherungsspiegel verändern sie nicht. Für Bestandsverträge Kapital, verbleibende Kosten und Restlaufzeit einzeln prüfen. Beschreibende Vertragsfelder sind keine validierten Zahlenquellen.

Keine automatische Erstellung einer Aufgabe für 009. Die [Abstimmung zu 009](https://github.com/Artur-Finansea/Finansea-Beraterwelt-Uni/blob/e679c50d545593d4185569d67f9672897cb00799/berichte/008.1/Abstimmung-009.md) bleibt eigenständig. Mit Marius insbesondere den Zugriff nach Übergabe und die Einbindung in die Akte klären.

## 10. Offene Entscheidungen vor der Umsetzung

| Entscheidung | Vorschlag zur Prüfung durch Artur |
| --- | --- |
| Zeitmodell | Nachschüssige Standardrechnung wie im Sparbeispiel, echte Fälligkeit je Produkt angeben. Behandlung von Rumpfperioden und Dynamikterminen belegen. |
| Kostennachweise | Welche Unterlagen belegen Alpha-Basis, Dynamiknachverrechnung, Endkosten, Risikobeiträge und Kosten im Fonds? Abweichende Verfahren mit eigenen Referenzfällen freigeben. |
| Vergleichsbudget | Produktbeiträge und gesamten Kundenaufwand nebeneinander anzeigen. Optional gleiches Gesamtbudget als gesonderte bestätigte Variante. Keine stille Ratenanpassung. |
| Bestandsverträge | Stichtagswert und tatsächlich übertragbares Kapital getrennt prüfen. Umgang mit Restschuld, Mindestguthaben und Unterdeckung festlegen. |
| Grenzen | Zulässige Laufzeiten, Variantenanzahl und maximale Beträge für Validierung und Laufzeitbegrenzung festlegen. |
| Garantien, Steuern, Renten | Jeweils eigene fachliche Prüfung vor numerischer Modellierung. Keine Tarife aus Produktnamen ableiten. |

## 11. Rückblick auf die Konzeptphase vor Arturs Freigabe

Am 19.12.2026 zeigten Git und GitHub `main` auf `02d28be` sowie `feature/versicherungsspiegel` auf `e679c50`. [PR #1](https://github.com/Artur-Finansea/Finansea-Beraterwelt-Uni/pull/1) war ein offener, technisch konfliktfreier Entwurf ohne Reviews. Keine weiteren veröffentlichten Branches, Pull Requests oder neuen Commits sichtbar. Das Mitgliedsereignis vom 18.12. belegt keine Entwicklungsleistung. Marius’ lokaler Stand ist unbekannt.

Artur definierte im Auftrag 008.2a Produkte, Parameter, Warnungen und den 9.000-€-Prüffall. Codex prüfte Projektstand und Quellen, entwickelte diesen Vorschlag und kontrollierte ausgewählte Rechenwerte unabhängig. Die [Referenzfälle](Referenzfaelle.md) trennen mathematische Sollwerte von späteren Softwaretests. Keine programmierten Rechenfunktionen, keine Migrationen, keine persönliche Abnahme und keine neuen Anwendungstests in diesem Auftrag.

Zur Konzeptphase gehörten dieser Bericht und der Referenzfallkatalog. Die vorherige Bestandsaufnahme bleibt separat im ursprünglichen Arbeitsordner. Die frühere Abhängigkeit von der Integration des Versicherungsspiegels wurde durch Arturs Folgeauftrag für den eigenständigen Kern aufgehoben.

## 12. Verlauf der technischen Arbeit am 19.12.2026

1. Nach Sicherung und Branchprüfung die fachlichen Aufgaben in Eingabeprüfung, Zahlungsplan, Kosten, Simulation, Kennzahlen und Vergleich aufgeteilt. Die Berechnung verwendet ausschließlich Python-Standardbibliotheken.
2. Der erste Referenzlauf erreichte 100 %, beendete sich jedoch nicht regulär. Der eigene hängende Prozess wurde beendet. Die Wiederholung ohne pytest-Cache lieferte 21/21, einschließlich getrennter Tests für R13a und R13b. Die Ursache des Hängers ist nicht abschließend belegt.
3. Der erste erweiterte Lauf meldete 59 bestandene und einen fehlgeschlagenen Test. Der falsche Erwartungswert von −110 € berücksichtigte nur die Restschuld. Am letzten Termin ergeben 1.200 € Auszahlung minus 100 € Beitrag minus 110 € Ablösung genau 990 € Zufluss. Die Korrektur betraf den Test. Danach bestanden alle 60 bis dahin vorhandenen Tests.
4. Die Bestätigung wurde von der Ergebnisermittlung getrennt. Zur Prüfung von Unterdeckung und kapitalabhängigen externen Kosten wird vorab der Buchungsverlauf benötigt. Vergleichskennzahlen und Renditen werden erst nach Bestätigung der Abweichungen berechnet. Für eine Einzelvorschau lassen sich trotz offener Restschuld Teilergebnisse mit gesperrter Kundenrendite und gesperrtem Kundenertrag anzeigen.

## 13. Umgesetzter Rechenkern 008.2a-1

Die folgenden Dateien sind neu im Worktree. Die API ist eine lokale Python-Schnittstelle. Alle Eingaben und Ergebnisse bleiben im Arbeitsspeicher.

| Datei | Aufgabe und Entscheidungen |
| --- | --- |
| [__init__.py](../../backend/retirement/__init__.py) | Modellversion für den Vergleich und seine Bestätigungen |
| [inputs.py](../../backend/retirement/inputs.py) | Unveränderliche Eingabeobjekte, Dezimaltext, Modellgrenzen und isolierter Rechenkontext |
| [schedule.py](../../backend/retirement/schedule.py) | Fälligkeiten, Dynamik, ausdrückliche Zahlungspläne und Zuzahlungen |
| [costs.py](../../backend/retirement/costs.py) | Kostenregeln, Überschneidungen, Finanzierung, Alpha-Verteilung und Unterdeckung |
| [simulation.py](../../backend/retirement/simulation.py) | Getrennte Konten, Zeitachse, Monats- und Jahresstände mit Saldenprüfung |
| [metrics.py](../../backend/retirement/metrics.py) | Saldierte Zahlungsströme, Nullstellensuche und Vergleiche |
| [comparison.py](../../backend/retirement/comparison.py) | Vorabprüfung, Bestätigung und Abweichungen zur ersten Variante |

### Ausführbares Beispiel im Projektstamm

```python
from dataclasses import replace
from backend.retirement.inputs import Scenario
from backend.retirement.comparison import compare

a = Scenario("A", months=360, market="0", costs=(), rate="100")
b = replace(a, name="B", rate="125")
vorab = compare((a, b))
hinweis = next(n for n in vorab.notices if n.field == "paid")
print(hinweis.delta, hinweis.percent)
freigabe = vorab.confirm("Unterschiedliche Budgets bewusst vergleichen")
vergleich = compare((a, b), freigabe)
print([r.total.closing for r in vergleich.results])
```

Die Eingabe enthält bewusst keine Marktrenditevorgabe. Beim Erzeugen des Objekts sind Marktsatz und Kostenangabe erforderlich. `costs=()` ist die ausdrückliche Annahme eines kostenfreien Beispiels. `None` steht für eine Datenlücke. Die aufrufende Stelle muss alle anwendbaren Tarifkomponenten liefern. Der Kern kann verschwiegene Kosten nicht aus Namen erkennen.

Bei mehreren Szenarien ist `compare` der Einstieg. Varianten als Tupel übergeben. Erster Eintrag ist die Referenz. `simulate` ist für die einzelne Rechnung mit geprüften Eingaben vorgesehen. Ungültige Einzelrechnungen liefern typisierte Ausnahmen. Der Vergleich sammelt die erste blockierende Ursache je betroffener Variante. Ungültige Variantenanzahl und falsche Behältertypen werden schon beim Aufruf zurückgewiesen.

### Lesbare Warnungen und fachliche Grenzen

- `error` blockiert ungültige Daten oder Unterdeckung. Die erste betroffene Regel, der Monat und der Fehlbetrag sind nachvollziehbar.
- `incomplete` kennzeichnet Datenlücken. Eine fehlende Gebühr wird nicht in eine Null verwandelt. Eine Einzelvorschau mit ungeklärter Restschuld enthält nur die berechenbaren Kennzahlen. `total_costs` bleibt bei unvollständig quantifizierbaren Gesamtkosten leer. `explicit_costs` enthält tatsächlich erfasste Abzüge.
- `confirmation_required` liefert Hinweise mit Variante, Feld, Werten, Einheit und Auswirkung. `rate` betrifft den Sparbetrag je Termin, `paid` alle Einzahlungen, `expense` das Kundenbudget, `market` die Renditeannahme und `outflows` die Folge der saldierten Kundenaufwendungen. Auch Rhythmus, Zahlungsphase, Dynamik, Laufzeit, Garantien, Steuerannahme und Vergütung werden getrennt verglichen. Die Begründung gilt für alle Hinweise genau dieses Eingabestands und dieser Modellversion.
- `ok` gibt die berechneten Varianten und deren Differenzen frei. Bestätigte Warnungen bleiben erhalten. Bei Änderung der Eingaben ist der frühere Nachweis für weiter bestehende Abweichungen ungültig. Eine fachliche Bestätigung im Kern ist kein Identitäts- oder Berechtigungsnachweis.
- Alle Geldwerte sind EUR. Die Berechnung verwendet 60 signifikante Stellen, für Wurzeln 80 und für die Zinssuche 84. `cents` rundet mit ROUND_HALF_UP. Feste Kundenbeträge besitzen maximal zwei Dezimalstellen. Prozentuale Modellkosten bleiben intern ungerundet. `book_cents=True` ist für eine belegte abweichende Buchungsrundung vorgesehen. Bei Gebühren auf denselben Kapitalstand wird die Basis vor dem ersten Abzug eingefroren.
- `Cost` verwendet `kind`, `basis`, `unit`, `location` und den inklusiven Monatsbereich `start` bis `end`. Einmal- und regelmäßige Festbeträge verwenden die angegebene Phase, die jährliche Stückgebühr fällt im zwölften Monat des jeweiligen Regeljahrs an. Verteilte Stückkosten werden anteilig gebucht. Alpha mit Verteilungsdauer null fällt am Start nach frühen Einzahlungen an. Die Verteilung über den Horizont hinaus wird als offener Rest ausgewiesen. Bei Rumpfperioden von Alpha ist die belegte Bewertungssumme `assessed` anzugeben.
- `Payment` enthält je eine ID, Monat ab 1, Betrag, Phase und Quelle. Für einen belegten Bestand sind `existing=True`, Beleg, explizite Fälligkeiten, Restzahlungsdauer und erster Dynamiktermin erforderlich. Der Zahlungsplan enthält bereits die dynamisierten Beträge. Bei keiner Dynamik im Modellzeitraum kann der erste Termin außerhalb des Horizonts angegeben werden. Bei einem Wechsel zeigt `transfer_loss` die einmalige Differenz zwischen `initial` und `transfer`. Kein zusätzlicher Eintrag derselben Wechselkosten zulässig.
- `Financing` erfasst extern finanzierte Honorare mit einem Tilgungsplan. Jede Rate wird nach Tilgung, Zinsen und Gebühren aufgeteilt. Die Zahlung liegt am Monatsende. Kein gleichzeitiges separates Einmalhonorar für denselben finanzierten Betrag. Bei offenem Kapital ist ein dokumentierter Ablösebetrag für die Nettorechnung erforderlich.

### Technische Grenzen und Renditestatus

Freigegebene Grenzen sind 1 bis 1.200 Monate, eine Vorschau oder zwei bis fünf Vergleichsvarianten und maximal 100.000.000 € je eingegebenem Geldbetrag. Dynamisierte Folgebeträge und resultierendes Kapital dürfen diese Eingabegrenze überschreiten. Beträge werden als Dezimaltext mit Punkt erfasst. Sätze sind Brüche. Technische Schutzgrenzen sind 40 Zeichen je Dezimaltext, maximal 32 Nachkommastellen bei Sätzen, keine Exponentenschreibweise, 160 Zeichen je Bezeichnung, 500 Zeichen je Bestätigungsgrund, 64 Kostenregeln und jeweils höchstens 2.400 explizite Einträge für Raten und Zuzahlungen. Höchstens eine Finanzierungsrate pro Monat. Markt und Inflation liegen über −100 % bis einschließlich 1.000 % jährlich, Dynamik und Anteilswerte zwischen 0 und 100 %. Diese technischen Obergrenzen sind keine Prognosen oder Tarifvorgaben.

Die Zinssuche prüft nach zeitlicher Saldierung die Vorzeichen der nicht verschwindenden Zahlungen. Nullmonate bleiben in der Zeitreihe erhalten. Bei einem Wechsel wird die Lösung über eine Intervallsuche mit maximal 160 Erweiterungen und 300 Halbierungen eingegrenzt. `ok` setzt einen absoluten Kapitalwertrest unter 0,005 € und eine jährliche Intervallbreite unter 10⁻¹² voraus. `not_converged` enthält keine Rendite. `indeterminate` gilt bei vollständig verschwindenden Zahlungen, `no_sign_change` bei gleichgerichteten Zahlungen und `unresolved_debt` bei ungeklärter Restschuld.

Drei gleich weit auseinanderliegende nicht verschwindende Zahlungen mit zwei Vorzeichenwechseln erlauben eine quadratische Gegenprüfung. `multiple_roots`, `repeated_root` und `no_root` unterscheiden mehrere verschiedene, eine doppelte und keine reelle Lösung. `roots` enthält hier die diagnostischen Monatszinsen. Für komplexere, nicht unterstützte Folgen gilt `unsupported_sign_changes`. Eine beliebige Jahresrendite wird nicht gewählt.

## 14. Ausgeführte Prüfungen und Ergebnis

Verwendet wurde der bestehende Python-Interpreter im ursprünglichen `backend/.venv/Scripts`. Das Arbeitsverzeichnis aller Tests war der separate Worktree. Im Folgenden bezeichnet `$python` den vollständigen Pfad zu diesem Interpreter. `-B` vermeidet Python-Bytecode und `-p no:cacheprovider` deaktiviert den pytest-Cache. Der erste Referenzlauf ohne diese Cacheoption ist in Abschnitt 12 dokumentiert.

```powershell
& $python -B -m pytest backend/tests/test_retirement_reference.py -q --tb=short
& $python -B -m pytest backend/tests/test_retirement_reference.py -q --tb=short -p no:cacheprovider
& $python -B -m pytest backend/tests/test_retirement_reference.py backend/tests/test_retirement_limits.py -q --tb=short -p no:cacheprovider
& $python -B -m pytest backend/tests -q --tb=short -p no:cacheprovider
npm.cmd ci --prefix frontend --no-audit --no-fund
npm.cmd test --prefix frontend
npm.cmd run lint --prefix frontend
npm.cmd run build --prefix frontend -- --emptyOutDir=false
```

| Prüfung | Tatsächlicher Stand am 19.12.2026 |
| --- | --- |
| [R01 bis R20](../../backend/tests/test_retirement_reference.py) | 21 Tests einschließlich R13a und R13b bestanden |
| [Zusatzfälle](../../backend/tests/test_retirement_limits.py) | 51 Prüfungen einschließlich parametrisierter Grenzfälle bestanden |
| Kern separat | 72/72 in 0,46 s im abschließenden Lauf |
| Backend vollständig | 115/115 in 23,16 s einschließlich der 72 Kernprüfungen und 43 bisherigen Tests mit isolierten Datenbanken |
| Frontend | 18/18 Tests, Oxlint und Vite-Build erfolgreich. Die Installation verwendete die bestehende Lockdatei. |
| Zwischennachweise | Nach 60 Kernprüfungen weiterer Lauf mit 68/68 sowie 111/111 im Backend. Vier zusätzliche Prüfungen zu Rundung, Eingabegrenze, Finanzierung und Deflation folgten vor dem Abschlusslauf. |

Der Worktree basiert auf dem gemeinsamen Hauptstand ohne 008.1. Die sieben Backend- und vier Frontend-Erweiterungen aus 008.1 sind deshalb in diesen Zahlen nicht enthalten. Die 72 Kernprüfungen sind Teil der 115 Backend-Tests und werden nicht erneut addiert. Kein Browser-, Docker-, PDF- oder Azure-Test, keine Tabellenkalkulation und keine persönliche Abnahme von 008.2a. Keine Änderungen an Webanwendung, Datenbank oder Startablauf.

## 15. Übergabe an Artur und Marius

Arturs Quelle ist die Freigabe der Modellentscheidungen zusammen mit `Codex-Auftrag-008.2a.md`. Codex erstellte die Sicherung, den separaten Worktree, die Python-Module, unabhängige Sollwerttests und die Dokumentation. Ein eigener Beitrag von Marius zu diesem Rechenkern ist nicht belegt. Seine Aufgabenverwaltung und das Dashboard bleiben unberührt. Keine fachfremden Dokumente aus dem anderen Branch übernommen.

Für die Präsentation eignen sich die Budgetwarnung über 9.000 €, die unterschiedliche Kundenrendite trotz identischer Kapitalentwicklung und der Nachweis über die Monatsbuchungen. Die unabhängigen Rechenbeispiele prüfen ein Modell. Die Übertragbarkeit auf reale Tarife ist gesondert zu prüfen.

Nächste Schritte sind die fachliche Abnahme der synthetischen Testfälle, das gemeinsame Review und die ausdrückliche Freigabe vor jeder Veröffentlichung. Für eine spätere Integration die zentralen Dokumente mit dem dann aktuellen Hauptstand abgleichen. Steuerberechnung, Garantieleistungen, Verrentung, Kundenoberfläche, Speicherung und Zugriff auf den Versicherungsspiegel bleiben eigene Arbeitsschritte.

## 22.12.2026 · Gemeinsame Prüfrunde 008.2a und 008.2b beendet

Artur bestätigte im Chat die Schritte 1 bis 11 und die Jahresangaben. Nach den Schritten 1 bis 4 folgten die Warnung bei 130 €, Speichern und Wiederöffnen, Versionsschutz, Produktwechsel, externes Honorar, Kostenfall P10 und Kundenansicht mit Vollbild. Auf die Aufgabe zu eigenen Produktvorlagen (Schritt 12) antwortete Artur „keine tests mehr passt alles“. Damit endete die Runde mit positiver Gesamtrückmeldung. Die Durchführung des Vorlagentests und aller separaten Referenzfälle aus 008.2a ist damit nicht einzeln belegt. Keine weiteren Prüfungen angesetzt. Die persönliche Abnahme durch Marius bleibt offen.
