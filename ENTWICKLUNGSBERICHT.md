# Finansea-Beraterwelt – Übergabe an ChatGPT

Dieses Archiv enthält die Entwicklung bis einschließlich 008. Ab der [Umstellung auf parallele Entwicklung](berichte/Organisation/Artur.md) liegen neue Berichte je Auftrag und Person unter `berichte/<Auftrag>/<Vorname>.md`. Siehe [Zuständigkeiten](ZUSAMMENARBEIT.md) und [Vorlage](berichte/VORLAGE.md).

## 16.12.2026 – Abnahme und Übergabe von Auftrag 008

Artur bestätigte am 16.12.2026 die [persönliche Abnahme](ABNAHME-008.md) mit 6/6 Prüfungen der Kundenberatung, 5/5 der Beratungshistorie und 5/5 zu Sicherheit und Integration. Er nannte keine Verbesserungswünsche. Mit 37 früheren Prüfungen und den 16 aktuellen ergeben sich 53 bestandene manuelle Prüfungen. Marius’ Abnahmen zu 005, 006, 006.1, 007 und 008 stehen aus.

**Grenze des Nachweises.** Der automatisierte Backend-Test prüft die Ablehnung einer veralteten Revision mit HTTP 409. Für diesen Teil von Schritt 5 liegt keine ausdrückliche persönliche Bestätigung von Artur vor.

**Erneute Prüfungen.** 43/43 Backend-Tests und 18/18 Frontend-Tests bestanden. Vite meldete beim ersten Lauf einen Zugriffsfehler am temporären Cache. Die Wiederholung bestand ohne diese Meldung. Lint, Build und beide Compose-Konfigurationsprüfungen erfolgreich. Kein erneuter Browserlauf, Containerstart oder Azure-Test bei der Abnahme. Ausschließlich Dokumentation nachgeführt.

Als Nächstes Marius’ Rückmeldungen ergänzen und die Felder und Rechte für den Versicherungsspiegel 008.1 klären. Der folgende Eintrag beschreibt den Entwicklungsstand vor Arturs Abnahme.

## 15.12.2026 – Auftrag 008 · Kundenberatung und Beratungshistorie

**Übergabestand.** Die Erweiterung liegt lokal auf Basis von `e7777ea`. 43 Backend- und 18 Frontend-Tests bestanden. [Startanleitung](README.md) und [16 persönliche Prüfschritte](ABNAHME-008.md) liegen vor. Beide persönlichen Abnahmen stehen aus. Kein Commit und kein Push.

### Fachlicher Ablauf

Im Erstgespräch entsteht eine erste Orientierung. Die anschließende Bestandsaufnahme kann ausgewählte Ergebnisse direkt aufgreifen. Die sechs Gesprächsarten unterscheiden den Anlass der Arbeit. Eine feste Abfolge wird nicht erzwungen. Bestandsaufnahme, Bedarfsanalyse, Ergebnisgespräch, Vertragsberatung, Jahresgespräch und Sonstiges Kundengespräch verwenden dasselbe Formular.

Der Gesprächstag, der angemeldete Autor und der Anlass ordnen den Eintrag zu. Die Fachfelder trennen Wünsche und Bedürfnisse, besprochene Sparten, Handlungsbedarf, Empfehlungen und Gründe, Entscheidungen, offene Fragen, Absprachen und den lokalen Folgetermin. Interne Notizen sind gesondert abgelegt. Das System gibt selbst keine Empfehlung ab. Vor dem Abschließen erfordert eine eingetragene Empfehlung eine Begründung.

Die Akte umfasst Übersicht, Stammdaten, Beratungshistorie und die vier geplanten Bereiche Versicherungsverträge, Finanzanalyse, Beratungsdokumentation und Aufgaben. Die Hauptnavigation zeigt denselben Verlauf über alle berechtigten Akten. Geordnet wird nach Gesprächszeitpunkt absteigend, bei Gleichstand nach ID absteigend. Die Suche kombiniert Wörter aus Name, Nummer, Gesprächsart, Anlass und Berater. Kundenfilter, Gesprächsart, Status sowie inklusive Von- und Bis-Grenzen lassen sich gleichzeitig anwenden. Die Dashboard-Zahl umfasst alle sichtbaren Gespräche unabhängig von Status und Archivierung.

### Modell und Datenübernahme

Die alte SQLite-Prüfbedingung in `consultations` lässt nur Erstgespräch und Beratung zu. Die sechs fachlichen Arten als zusätzliche Werte dieser Spalte würden eine Änderung an der vorhandenen Tabelle erfordern. Daher verwendet die Anwendung weiterhin den Grundtyp Beratung und ergänzt über `db.create_all()` zwei Tabellen.

| Tabelle | Zweck |
| --- | --- |
| consultations | Bestehende gemeinsame ID, Kunde, Autor, Gesprächstag, Grundtyp, Betreff, Status, interne Notiz und Erstellungszeit |
| first_meetings | Unveränderte Erweiterung der Erstgespräche aus 007 |
| advice | Pro Folgeberatung höchstens eine Erweiterung mit Unterart, strukturierten JSON-Feldern, optionaler Quellen-ID, Revision und Änderungszeit |
| consultation_addenda | Beliebig viele Nachträge mit Fremdschlüsseln zu Gespräch und Autor, Text, Erstellungszeit und eigener Freigabe |

Quelle ist das nach Gesprächsdatum jüngste abgeschlossene Erstgespräch derselben Akte mit mindestens einer Freigabe. Die gemeinsame Funktion `released_answers` wählt ausschließlich freigegebene Felder aus. Ziele, Erwartungen und finanzielle Sicherheit bilden die editierbare Vorbelegung der Wünsche. Prüfthemen und Vereinbarungen werden separat übernommen. Die Quelle bleibt als Verweis erhalten. Die aufklappbare Quellansicht zeigt die freigegebene Zusammenfassung einschließlich freigegebener Modellwerte. Frühere Notizen und fremde Entwürfe werden nicht kopiert. Ein späterer Abschluss des Erstgesprächs ändert bereits erstellte Beratungen nicht rückwirkend.

Die Beratung speichert explizit. Für Geplant und Entwurf wird die Revision bei jeder Änderung geprüft. Die ursprüngliche Autor-ID bleibt auch bei Bearbeitung durch die Administration erhalten. Eine vollständige Versionshistorie aller Entwurfsänderungen ist nicht vorgesehen. Ein Abschluss oder Abbruch lässt sich über die API nicht wieder öffnen oder überschreiben. Eine Ergänzung erzeugt eine eigene Zeile und lässt den Abschluss unverändert. Altbestände ohne Erweiterung sind zur Wahrung der Altinhalte lesbar und schreibgeschützt. Bei alten Einträgen wird beispielsweise „geplant“ nur in der Ausgabe zu „Geplant“ vereinheitlicht.

### REST-Schnittstelle und Schutz

| Methode und Pfad | Verhalten |
| --- | --- |
| GET `/api/history` | Sichtbaren Verlauf mit optionalen Parametern `customer_id`, `q`, `kind`, `status`, `from`, `to` laden |
| POST `/api/customers/{cid}/advice` | Geplante Beratung oder Entwurf für aktive Akte anlegen |
| GET `/api/customers/{cid}/history/{mid}` | Berechtigte Details und sichtbare Nachträge lesen. Für die interaktive Erstgesprächsansicht bleibt die Schnittstelle aus 007 zuständig. |
| PATCH auf demselben Pfad | Beratungsfelder mit passender Revision aktualisieren. Nicht übergebene Felder bleiben bestehen. |
| POST `/api/customers/{cid}/history/{mid}/addenda` | Endgültigen Nachtrag zu einem Abschluss in einer aktiven Akte hinzufügen |

Aktives Konto, Sitzung und CSRF werden über die bestehenden Schutzfunktionen geprüft. Flask schränkt die SQL-Abfrage für Berater auf aktuell zugewiesene Kunden ein und prüft zusätzlich die konkrete Gesprächs-ID innerhalb der angefragten Akte. Die Freigabe wird vor der Textsuche ausgewertet. Fehlender Zugriff und fehlendes Objekt führen beim Einzelzugriff zu HTTP 404. Ungültige Eingaben ergeben HTTP 400, Versionskonflikte oder Schreibschutz HTTP 409.

| Rolle | Zugriff nach Übergabe |
| --- | --- |
| Bisheriger Berater | Kein regulärer Zugriff auf die übertragene Akte, auch nicht auf selbst verfasste Gespräche |
| Neuer Berater | Eigene Einträge sowie freigegebene Abschlüsse. Bei Erstgesprächen gilt die Auswahl einzelner Felder. Bei Folgeberatungen gilt eine gemeinsame Freigabe für Anlass und Fachfelder. Die internen Notizen und die verknüpfte Quellansicht des Vorgängers fehlen. |
| Administrator | Alle Gespräche einschließlich interner Notizen. Bearbeitbar bleiben nur offene Einträge aktiver Akten. |

Nachträge benötigen immer Zugriff auf das zugrunde liegende Gespräch. Interne Nachträge sehen nur der weiterhin berechtigte Verfasser und die Administration. Andere berechtigte Berater sehen ausschließlich ausdrücklich freigegebene Nachträge. Es gibt keine Änderungs- oder Löschroute dafür. Der Schutz gilt auf Anwendungsebene. Die SQLite-Datei ist kein revisionssicheres Archiv.

### Integration der bestätigten Werkzeuge

Artur hat 008.1 Versicherungsspiegel, 008.2 Altersvorsorgevergleich nach funktionalem Vorbild von Honorarkonzept und 008.3 Beratungsdokumentation mit PDF-Ausgabe bestätigt. Als gemeinsamer Bezug dienen Kunden- und Gesprächs-ID. Verträge können später einer Akte zugeordnet, Vergleichsstände mit einem Gespräch verknüpft und Dokumentversionen aus einem ausdrücklich ausgewählten Stand erzeugt werden. Eine Freigabe für Berater ist keine automatische Erlaubnis für den Versand oder eine Kundenausgabe. Die drei Werkzeuge sind separat geplant und in 008 nicht implementiert.

### Prüfprotokoll und Grenzen

- 43/43 Backend-Tests mit isolierten Datenbanken bestanden. Vier zusätzliche Testabläufe prüfen die sechs Arten, Suche und Reihenfolge, Entwurf, Teiländerung, Abschluss, Nachträge, fremde Akten, Wechsel, Archiv und Migration. Die Migration wurde zweimal über einem 007-Schema mit Erstgespräch und älterer Beratung ausgeführt. Der ursprüngliche Erstgesprächsabruf blieb gleich.
- 18/18 Frontend-Tests bestanden. Fünf neue Tests prüfen Navigation, Formular, Filter, Zeitleiste, gesperrte Ansicht und Nachträge. Oxlint und Vite-Build erfolgreich. Die anfängliche Warnung zur Datumserzeugung während des Renderns wurde durch einmalige Initialisierung behoben.
- Beide Compose-Konfigurationen geprüft. Nur die isolierte Demo gebaut und gestartet. In der Akte Lina Beispiel wurde eine Bestandsaufnahme als geplant angelegt. Freigegebenes Ziel und Erwartung aus 007 erschienen im Formular. Nach Eingabe der Fachfelder, interner Testnotiz und Folgetermin wurde ein Entwurf gespeichert und wieder geöffnet. Abschluss mit Freigabe, gesperrte Felder und ein interner Nachtrag mit Autor und Zeit wurden im Browser geprüft. Die fiktiven Einträge bleiben im Demo-Volume.
- In der globalen Historie ergaben Suche, Typ, Status und beide Datumsgrenzen zusammen einen Treffer. Der Nachtrag blieb sichtbar. Das Demo-Konto Marius fand den fremden Testeintrag nicht. Der eigentliche Beraterwechsel und der Abbruch wurden automatisiert im Backend getestet. Bestehende Demo-Zuordnungen wurden nicht für den Browserlauf verändert.
- „Zur Akte“ führte aus dem global geöffneten Erstgespräch zunächst zum Verlauf. Nach Korrektur und erneutem Build führte der Button zur richtigen Akte. Bei 390 × 844 Pixeln wurden Kundenfilter, Detaildialog und Rückweg geprüft. Die gemessenen Breiten zeigten keinen horizontalen Überlauf. Die breite Ansicht wurde ebenfalls verwendet.
- Keine persönliche Abnahme, kein neues reguläres Docker-Deployment, kein Azure-Test. Die Listenfilterung erfolgt teilweise im Backend-Speicher. Vor größeren Datenmengen sollten SQL-Filter, eine eigene Zählabfrage und eine Seitennavigation geprüft werden. Der Folgetermin löst weder einen Kalendereintrag noch eine Aufgabe aus.

**Nächster Schritt.** Persönliche Abnahmen dokumentieren und den Datenbedarf für 008.1 mit Artur und Marius klären.

## 15.12.2026 – Auftrag 007 · Interaktives digitales Erstgespräch

**Persönliche Abnahme am 15.12.2026.** Artur hat Auftrag 007 auf Basis von `adba6cf` mit 15/15 bestandenen Prüfungen abgenommen. Er bestätigte jeweils fünf Prüfungen zur Gesprächsführung, zu Inhalten und Berechnungen sowie zu Präsentation und Abschluss. Dazu gehörten natives Vollbild im normalen Browser und das erneute Öffnen schreibgeschützter Abschlüsse. Er nannte keine Verbesserungswünsche. **Marius’ persönliche Abnahme steht weiterhin aus.**

Für die Veröffentlichung wurden 39 Backend- und 13 Frontend-Tests erfolgreich wiederholt. Lint, Build und beide Compose-Konfigurationsprüfungen waren erfolgreich. In diesem Abnahmeschritt wurden nur Dokumente geändert und keine weiteren Browser- oder Azure-Tests durchgeführt.

[Abnahmeprotokoll für Artur und Marius](ABNAHME-007.md) und [Startanleitung](README.md). Die früheren Abnahmen sind weiter unten chronologisch dokumentiert.

### Vom Vortrag zum Gespräch

Als Primärmaterial diente die bereitgestellte Datei „Finansea - Präsentation Erstgespräch.pptx“. Codex las bei allen 29 Folien die Textinhalte und die jeweils verknüpften Sprechernotizen über die XML-Beziehungen im PPTX-Archiv. Reine Abschnittstrenner enthalten teils nur die Seitennummer als Notiz. Die Vorlage, Fotos, private Kontaktdaten und der persönliche Lebenslauf wurden nicht in die Anwendung kopiert.

| Folien | Fachliche Ableitung | Umsetzung |
| --- | --- | --- |
| 1–6 | Ankommen, Zeitrahmen, Rollen und Arbeitsweise klären | Persönliche Vorstellung durch den anwesenden Berater. Einstieg mit drei Phasen, Marktvergleich und Gesprächshinweis zur Vergütung. |
| 7–9 | Alltag, Veränderungen, Erfahrungen, Sicherheit, Erwartungen und Ziele | Getrennte Freitexte. Das wörtliche Erwartungsfeld wird im Abschluss wiederverwendet. |
| 10–13 | Zahlungsströme und Vermögen auseinanderhalten | Haushalt und Bilanz getrennt. Ein selbst genutztes Haus zählt zum Vermögen, der Kredit zur Restschuld, die Rate zu den Ausgaben. Die Einordnung auf Folie 12 wurde dafür korrigiert. Einkommen schützen, frühzeitig sparen und Verpflichtungen prüfen. |
| 14–15 | Folgen unterschiedlicher Einkommensausfälle | Krankheit als Quotenszenario, dauerhafter Ausfall als Schutzwunsch. Angehörige und Todesfall als Gesprächsimpuls. Keine Gesundheitsfragen. |
| 16–21 | Ruhestandswunsch, Punkte, Inflation und Renteninformation | Bedarfs- und Rentenvergleich in heutiger Kaufkraft. Gesonderte Darstellung der nominalen Kosten und der Kaufkraft eines festen Budgets. |
| 22–26 | Ziele aufgreifen, vorhandene Absicherung einordnen, gemeinsam entscheiden | Finanzhaus mit acht Themen auf drei Ebenen und vier Statuswerten. Übernahme in die Zusammenfassung. Keine vollständige DIN-Analyse. |
| 27–29 | Unterlagen, Frist, Folgetermin und Nachbereitung | Checkliste, Entscheidung, Vereinbarungen und interne Notiz. Vollständige Aufnahme, Vertragsprüfung und Ergebnisgespräch bleiben spätere Prozessschritte. |

Die Vorlage verteilte Fragen, Hinweise und Rechenbeispiele auf einzelne Seiten. Die Webanwendung verwendet dieselben Antworten in mehreren Ansichten. Ein geändertes Gehalt aktualisiert Haushalt und Einkommensausfall. Der Rentenwunsch steuert Kaufkraft und Lücke. Die wiederholte Übertragung von Werten entfällt. Ob dadurch tatsächlich Zeit gespart wird, wurde nicht gemessen.

### Rechenmodelle und Primärquellen

Quellenprüfung am 15.12.2026. Das gespeicherte Vergleichsmodell verwendet den gemeinsamen Bezugszeitraum **Juli bis Dezember 2026**. Es ermittelt keine gesetzlichen Ansprüche. Für andere Zeiträume muss die fachliche Grundlage erneut geprüft werden. Der Modellstand bleibt bei abgeschlossenen Gesprächen gespeichert.

| Parameter | Gültigkeit und Quelle | Verwendung |
| --- | --- | --- |
| Vorläufiges Durchschnittsentgelt 51.944 € und jährliche Beitragsbemessungsgrenze 101.400 € | Kalenderjahr 2026, allgemeine Rentenversicherung. [Bundesregierung, Rechengrößen 2026](https://www.bundesregierung.de/breg-de/aktuelles/beitragsgemessungsgrenzen-2386514) | Jahresbrutto vor der Punktberechnung begrenzen. Keine pauschale Rundung auf 1,95 Punkte. |
| 42,52 € je Entgeltpunkt und Monat | 01.07.2026 bis 30.06.2027 laut [DRV, Rentenwerttabelle](https://rvrecht.deutsche-rentenversicherung.de/SharedDocs/rvRecht/07_AktuelleWerte/A-C/awert_aktrtwt.html) | Modell der regulären Altersrente mit Zugangs- und Rentenartfaktor jeweils 1. [DRV, Rentenberechnung](https://www.deutsche-rentenversicherung.de/DRV/DE/Rente/Allgemeine-Informationen/Wie-wird-meine-Rente-berechnet/wie-wird-meine-rente-berechnet_node) |
| Ersatzquote 79 % und Inflation 2,5 % | Frei änderbare Beispiele aus den Notizen zu Folien 15 und 18–19, ohne gesetzliche Gültigkeit | Die Quote ist keine Krankengeldformel. [§ 47 SGB V](https://www.gesetze-im-internet.de/sgb_5/__47.html) knüpft die Leistung unter anderem an Regelentgelt und Nettoobergrenze. Persönliche Anspruchsvoraussetzungen, Beitragsabzüge und Sonderfälle werden nicht berechnet. |

**Formeln.** Geldbeträge in Euro. Die Darstellung rundet auf Cent, Zwischenergebnisse bleiben ungerundet. Fehlende Beträge zählen im Modell als null. Vor einer Freigabe prüfen, ob alle relevanten Eingaben vorliegen. Die Eingabegrenzen sind technische Modellgrenzen.

- Durchschnittliches Monatsnetto = Netto je Zahlung × Zahl gleich hoher Gehälter / 12. Überschuss = Durchschnittsnetto + weitere monatliche Nettoeinnahmen − monatliche Ausgaben. Ein Defizit bleibt negativ. Nettovermögen = aktueller Vermögenswert − Restschulden.
- Beispielersatz = Durchschnittsnetto × Quote / 100. Einkommenslücke = Durchschnittsnetto − Ersatz. Fehlbetrag für Ausgaben = positiver Teil von Kosten − Ersatz − sonstigem Netto. Dauerhafter Schutzbedarf im Szenario = positiver Teil von gewünschtem Nettoschutz − bereits vorhandenem Nettoschutz. Kein pauschales Schutzziel.
- Jahrespunkte = min(Brutto je Zahlung × Gehälter, 101400) / 51944. Monatsbruttorente = Jahrespunkte × gesamte Beitragsjahre × 42,52. Gleichbleibende relative Verdienstposition, keine individuellen Versicherungsverläufe. Mindestlücke im Modell = max(0, heutiger Nettowunsch − Modellbruttorente − sonstige Netto-Alterseinkünfte heute). Die Bruttorente ist vor Abzügen. Die tatsächliche Nettolücke kann größer sein.
- Preisfaktor = (1 + Inflation / 100) hoch Jahre bis zur Rente. Nominaler Monatsbedarf = heutiger Wunsch × Faktor. Ein heutiger 100-Euro-Korb kostet später 100 × Faktor. Mit 100 Euro erhält man noch 100 / Faktor Prozent des Korbs. Die künftige nominale Rente wird nicht prognostiziert.

### Datenfluss und Rechte

`MeetingList` startet und öffnet Einträge in der Kundenakte. `Meeting` verwaltet Entwurf, sichtbaren Speicherstatus und Navigation. `Guide` trennt Gesprächshinweise, Finanzhaus und Abschluss. `Finance` nutzt Eingabegruppen, Kennzahlen und Balken. `finance.js` rechnet unmittelbar im Browser. Flask validiert und berechnet beim Speichern neu. Die Schnittstelle nimmt keine vom Client bestimmten Ergebniswerte oder Autor-IDs entgegen.

Die neue Tabelle `first_meetings` verweist über ihren Primärschlüssel auf genau eine Zeile in `consultations`. Das Basismodell behält Kunde, Autor, Gesprächstag, Status und Erstellungszeit. JSON-Spalten bündeln geprüfte Antworten und die Ergebnisversion mit Parametern. Änderungszeit und Revision stehen separat. `init-db` legt fehlende Tabellen an. Bestehende Beratungen ohne Erweiterung werden weder konvertiert noch als neue Erstgespräche angezeigt.

| Pfad unter /api/customers/{id}/meetings | Funktion |
| --- | --- |
| GET und POST auf der Sammlung | Berechtigte Einträge auflisten bzw. Entwurf mit dem angemeldeten Autor anlegen |
| GET auf /{gespräch} | Gesamtansicht oder serverseitig reduzierte Freigabe |
| PATCH auf /{gespräch} | Entwurf mit Datum, Antworten, Status und passender Revision speichern. Bei veralteter Revision oder endgültigem Status HTTP 409. |

Sitzung, aktives Konto und CSRF gelten unverändert. SQLite serialisiert Schreibzugriffe vor der Rollenprüfung. Die Anwendung wartet nach der letzten Eingabe 600 ms. Änderungen während einer Anfrage werden anschließend erneut gespeichert. Erst nach Bestätigung ist der Stand gespeichert. Keine Offline-Warteschlange. Gegenläufige Änderungen benötigen eine erneute Öffnung. Abbruch und Abschluss sind endgültig. Datum und Uhrzeit des Folgetermins sind lokale Kalenderwerte ohne Zeitzonenumrechnung oder Kalendereinladung.

Berater benötigen die aktuelle Aktenzuordnung. Eigene Entwürfe können sie fortsetzen. Nach Übergabe verliert der Vorgänger den Kundenzugriff. Nachfolger sehen nur Abschlüsse mit Freigabe, deren Autor, Datum und ausgewählte Inhalte. Interne Notizen, Alltag, Vorbehalte, fremde Entwürfe und abgebrochene Gespräche werden nicht weitergegeben. Admins dürfen alle Inhalte lesen und Entwürfe bearbeiten. Die ursprüngliche Autor-ID bleibt bestehen. Archivierte Akten erlauben nur Lesen.

Die Präsentation erhält ein neu aufgebautes Objekt aus einer Positivliste. Die Auswahl der Rechenwerte gilt als Gruppe. Die Auswahl wirkt zugleich als spätere Freigabe an Nachfolger. Die Kundenansicht ersetzt die Verwaltungsoberfläche innerhalb derselben angemeldeten Sitzung. Sie ist kein eigener Sicherheitsbereich für unbeaufsichtigte Geräte. Die synchronisierte Ausgabe auf einen zweiten Bildschirm bleibt offen.

### Testnachweis und Grenzen

- 39 Backend-Tests mit isolierten Datenbanken bestanden, darunter Migration mit Altbestand, Wiederholung, Objektzugriff, Übergabe, Revision, Abschluss, Abbruch, Datenvalidierung und Formeln. 13 Frontend-Tests bestanden. Lint, Build und beide Compose-Konfigurationen erfolgreich.
- Nach dem Neubau der isolierten Demo auf Port 8081 musste der Browser zunächst neu laden. Mit dem Demo-Konto Artur in der Akte Lina Beispiel alle zehn Abschnitte besucht. Ziel, Erwartung und interne Testnotiz gespeichert. Bei 3.000 € netto und 2.000 € Ausgaben blieben auch nach Pause und Fortsetzung 1.000 €. Beispielverlust 630 €. Bei 4.000 € brutto, zwölf Zahlungen und 45 Jahren ergaben sich 1.768,12 € brutto und bei 2.500 € Wunsch 731,88 € Mindestlücke. Nach 35 Jahren mit 2,5 % ergaben sich nominal 5.933,01 €. Die Vorlage rundet gröber.
- Finanzhaus, Entscheidung, Vereinbarung, Unterlagen und Termine erfasst. In der Präsentation erschienen nur ausgewählte Ergebnisse. Die interne Testnotiz und die nicht freigegebene Vereinbarung blieben verborgen. Abschluss bestätigt und schreibgeschützt wieder geöffnet. Das fiktive Gespräch bleibt in der Demo erhalten.
- Der eingebettete Browser blockierte natives Vollbild. Nach einem weiteren Build wurde die kompakte Fensteransicht mit dem gespeicherten Gespräch erfolgreich getestet. Artur bestätigte anschließend natives Vollbild in seinem normalen Browser. Marius’ Abnahme und der Azure-Test bleiben offen. Kein neuer regulärer Docker-Start. Beraterwechsel und Abbruch wurden automatisiert im Backend geprüft.
- Oxlint meldete anfangs vermischte Komponentenexporte, Hook-Abhängigkeiten und einen Ref-Zugriff beim Rendern. Funktionen und Daten wurden ausgelagert, Ereignisse und Sperrzustand getrennt. Ein paralleler Vite-Testserver meldete eine Portkollision. Der zusätzliche Testserver läuft nun ohne WebSocket. Der abschließende Lauf war frei von diesen Meldungen.

Den Geschäftsprozess, die Beiträge und die nächsten Schritte dokumentiert das [Projekttagebuch](PROJEKTTAGEBUCH.md).

## 15.12.2026 – Übergabe nach Arturs Abnahme

Artur bestätigte für den [Funktionsstand 50fe95a](https://github.com/Artur-Finansea/Finansea-Beraterwelt-Uni/commit/50fe95a) alle 10 manuellen Prüfungen der Kundenverwaltung einschließlich Rollenrechten und Beraterwechsel sowie alle 5 Prüfungen des Demo-Schnelllogins. **Marius’ persönliche Abnahme von 005, 006 und 006.1 bleibt offen.**

Codex wiederholte die automatisierten Prüfungen. 35/35 Backend- und 8/8 Frontend-Tests, Lint, Build und beide Compose-Konfigurationen bestanden. Die Docker-Volumes sind getrennt. Das reguläre Backend-Image enthielt kein Demo-Modul und antwortete auf beide Demo-Routen mit HTTP 404. Die lokale Demo verweigerte den Schnelllogin ohne CSRF-Token mit HTTP 403. Der reguläre Start mit Demo-Schalter sowie der Demo-Start mit simuliertem Azure-Merkmal brachen wie vorgesehen ab. Kein neuer Browserlauf und kein Test auf Azure.

**Weiterarbeit.** Marius’ Ergebnisse im Tagebuch ergänzen. Vor der Umsetzung von Erstgespräch und Historie gemeinsam festlegen, wer nach einem Beraterwechsel frühere Notizen lesen darf. Die folgenden Abschnitte dokumentieren den damaligen Stand.

## 14.12.2026 – Tagesabschluss

**Die persönliche Abnahme von Auftrag 006 durch Artur und Marius steht aus.** Die Freigabe für Commit und Push gilt für den getesteten Zwischenstand. Die digitale Kundenakte und der isolierte Demo-Schnelllogin 006.1 sind umgesetzt. Zum Tagesabschluss wurden nur Dokumente ergänzt.

Erneut bestanden haben 35 von 35 Backend-Tests und 8 von 8 Frontend-Tests sowie Oxlint, Vite-Build und die Konfigurationsprüfung beider Compose-Dateien. Die Browserergebnisse unten stammen aus den jeweiligen Aufträgen. Beim Tagesabschluss gab es keinen neuen Browserlauf.

**Wiedereinstieg.** Zuerst die [Abnahme von 006](README.md) auf Port 8081 durchführen. Besonders beim Beraterwechsel prüfen, ob der bisherige Berater den Zugriff verliert und der neue die Akte sieht. Ergebnisse für 006 und 006.1 getrennt dokumentieren. Marius’ Prüfung von 005 ist ebenfalls offen. Vor der Gesprächshistorie klären, wer ältere Gesprächsnotizen nach einer Übergabe lesen darf.

## 14.12.2026 – Auftrag 006.1 · Lokaler Demo-Schnelllogin

**Ziel und Stand.** Für die persönliche Abnahme lassen sich Administrator, Artur und Marius im [lokalen Demo-Projekt](http://localhost:8081) direkt auswählen. Die [reguläre Anwendung](http://localhost:8080) bleibt parallel verfügbar. Die [README](README.md) enthält Start, Beispieldaten und Beenden. Beide Aufträge bauen auf `022361c` auf.

| Merkmal | Regulär | Lokale Demo |
| --- | --- | --- |
| Compose-Datei | `docker-compose.yml` | `docker-compose.demo.yml` als eigenständige Datei |
| Host-Port | 127.0.0.1:8080 | 127.0.0.1:8081 |
| Backend-Buildziel | `regular` ohne Demo-Modul | `local-demo` |
| Volume und Datei | `sqlite_data` mit `finansea.db` | `demo_data` mit `demo.db` |
| Browser-Cookie | `finansea_session` | `finansea_local_demo` |
| Login | E-Mail und Passwort | Passwortformular und drei Schnellwahl-Buttons |

### Ablauf und Schutz

Nur der gesonderte React-Build mit `VITE_LOCAL_DEMO=true` fragt `GET /api/auth/demo` ab. Erst bei erfolgreicher Antwort zeigt die Login-Seite die vom Backend definierten Optionen. Ein Klick sendet über den vorhandenen API-Client eine CSRF-geschützte Anfrage an `POST /api/auth/demo-login`. Der einzige erlaubte Parameter ist `alias` mit einem der Werte `admin`, `artur`, `marius`. Zusätzliche Felder, Benutzer-IDs und E-Mail-Adressen werden abgelehnt.

Bei der Initialisierung werden fehlende Konten mit zufälligen, nur als Werkzeug-Hash gespeicherten Passwörtern ergänzt. Die Tabelle `demo_accounts` existiert nur im Demo-Volume. Nach der ersten Bindung kann eine andere Person durch Übernahme einer E-Mail-Adresse den Schnellzugang nicht übernehmen. Bei gesperrtem Konto, geänderter Adresse oder falscher Rolle wird keine Sitzung erstellt. Die gemeinsame Funktion `start_session` erzeugt dieselbe Art von widerrufbarer Sitzung und erneuert den CSRF-Wert. Die Kunden-API bleibt unverändert.

Der reguläre Start wird bei aktiviertem Demo-Schalter abgebrochen. Die Demo verlangt die lokale Umgebung und genau den Demo-Datenbankpfad. Produktionswerte und erkannte Cloud-Merkmale lösen einen Fehler aus. Die Demo akzeptiert nur lokale Hostnamen und prüft beim Schnelllogin einen vorhandenen Origin-Header. Der Schutz setzt die dokumentierte lokale Netzwerkbindung voraus. Kein öffentlicher Tunnel und keine Demo-Images in der Cloud. Jede Person mit Zugriff auf die laufende lokale Demo kann dort Admin-Rechte erhalten.

### Prüfergebnisse und Grenzen

35 Python- und acht Frontend-Tests bestanden. Oxlint, Vite-Build, pip-Prüfung und Compose-Konfigurationen waren erfolgreich. Beide Projekte liefen gleichzeitig mit vier gesunden Containern. Im regulären Image fehlte das Demo-Modul. Im regulären ausgelieferten JavaScript fehlte der Schnelllogin-Aufruf. Die reguläre API lieferte HTTP 404 für den Schnelllogin, die Demo ohne CSRF-Token HTTP 403. In separaten Prozessen brachen der reguläre Start mit Demo-Schalter und der Demo-Start mit simuliertem Azure-Merkmal ab.

Im Docker-Browser-Test zeigte Port 8080 nur die reguläre Anmeldung. Auf Port 8081 wurden die drei Konten nacheinander an- und abgemeldet. Das Admin-Konto sah vier fiktive Akten und das Benutzermenü. Die Berater sahen jeweils ihre eigenen zwei Akten ohne Benutzermenü. Die Passwortanmeldung wurde automatisiert geprüft. Eine echte Azure-Bereitstellung und persönliche Abnahmen erfolgten nicht.

Für die Präsentation eignen sich die Gegenüberstellung beider Login-Seiten und die unterschiedliche Anzahl sichtbarer Kunden bei gleichem Demo-Bestand. Technische Referenzen sind die [Docker-Dokumentation zur Portbindung](https://docs.docker.com/engine/network/port-publishing/) und die [Flask-Hinweise zur Host-Prüfung](https://flask.palletsprojects.com/en/stable/web-security/).

## 14.12.2026 – Auftrag 006 · Kundenverwaltung und digitale Kundenakte

**Stand.** Auftrag 005 ist als [022361c](https://github.com/Artur-Finansea/Finansea-Beraterwelt-Uni/commit/022361c4b5c5704223582d84c5ef16103693e5cb) auf GitHub bestätigt. Artur hat 005 persönlich abgenommen, Marius noch nicht. Auftrag 006 läuft lokal auf [Port 8080](http://localhost:8080). Für 006 stehen beide persönlichen Abnahmen aus.

### Daten und Arbeitsablauf

Die React-Oberfläche bietet eine filterbare Übersicht, Anlage, persönliche Detailansicht und Bearbeitung. Ein Dialog bestätigt Archivierung, Reaktivierung oder Übergabe. Auf kleinen Bildschirmen ordnet CSS die Tabellenzellen untereinander an. „In Planung“ kennzeichnet noch fehlende Fachbereiche. Die aktiven Kunden werden aus der Datenbank gezählt.

Die bisherige ID bleibt Primärschlüssel. SQLite berechnet die unveränderliche Anzeige `K-000042` für ID 42 über eine virtuelle Spalte. Ein eindeutiger Index sichert die Nummer zusätzlich. Der Name und die Zuordnung können sich ändern, ohne dass sich die Nummer ändert. Bei einem Wechsel stehen der bisherige und der neue Berater, der handelnde Admin, der Zeitpunkt und die Kunden-ID in `advisor_changes`. Frühere Beratungen oder Aufgaben werden nicht umgeschrieben. Aus der Zeit vor dem Upgrade werden keine unbekannten Übergaben erfunden.

Beim Start prüft `migrate_customers` die vorhandenen Spalten, ergänzt fehlende Felder mit `ALTER TABLE ... ADD COLUMN` und setzt fehlende Änderungszeitpunkte auf die jeweilige Erstellungszeit. Anschließend ergänzt `create_all()` fehlende Tabellen. Ein wiederholter Start verändert bereits gespeicherte Zuordnungen nicht. Kunden werden nur über `demo-customers` ausdrücklich als Beispieldaten angelegt oder manuell über die Anwendung erfasst.

### REST, CRUD und Zugriffsprüfung

| HTTP-Aufruf | Verhalten |
| --- | --- |
| GET `/api/customers` | Sichtbare Liste. `q` durchsucht Namen und Nummer, `status` erlaubt `active` (Standard), `archived` oder `all`. Nur Admins dürfen nach `advisor_id` filtern. |
| GET `/api/customers/count` | Anzahl aktiver Kunden im erlaubten Bestand, unabhängig vom aktuellen Listenfilter |
| GET `/api/customers/<id>` | Einzelakte mit Kontaktdaten und Zeitstempeln. Fremde und fehlende Akten ergeben dieselbe Antwort mit HTTP 404. |
| POST `/api/customers` | Legt eine aktive Akte an und liefert HTTP 201. Admins müssen einen aktiven Berater angeben. Bei Beratern setzt Flask die Zuordnung selbst. |
| PATCH `/api/customers/<id>` | Ändert übergebene Felder. `is_archived` steuert Archivierung und Reaktivierung, `advisor_id` ist der Administration vorbehalten. |

CRUD umfasst Anlegen, Lesen, Ändern und Löschen. Hier decken POST, GET und PATCH die ersten drei Aktionen ab. Ein Archivkennzeichen erlaubt die Rückkehr zum aktiven Bestand und bewahrt Verknüpfungen. DELETE wird nicht angeboten.

Die Sitzungsprüfung aus Auftrag 005 liefert die Identität. Die Rolle steuert erlaubte Aktionen. Zusätzlich beschränkt die SQL-Abfrage die auswählbaren Datensätze anhand der aktuellen Berater-ID. Der Server prüft die Zuständigkeit vor der feldbezogenen Bearbeitungsprüfung. Ein manipuliertes Beraterfeld für eine eigene Akte liefert HTTP 403. Für nicht sichtbare Akten bleibt die Antwort HTTP 404. CSRF gilt auch für die Kunden-API.

Leere Pflichtnamen, ungültige E-Mail-, Telefonnummern- und Datumsformate, zukünftige Geburtstage, ungültige Postleitzahlen, unbekannte Felder und ungeeignete Berater führen zu HTTP 400. Suchwörter werden einzeln mit Groß-/Kleinschreibungsabgleich verarbeitet. SQL-Platzhalter in Benutzereingaben werden als Text gesucht. Nginx protokolliert API-Suchanfragen nicht mehr im Zugriffslog.

### Tests, Grenzen und nächste Schritte

- 23 Backend-Tests einschließlich aller bisherigen Tests und sechs Frontend-Tests bestanden. Lint, Vite-Build, pip-Prüfung, Compose-Konfiguration und Nginx-Prüfung erfolgreich.
- Der Migrationstest erhielt eine archivierte Akte mit ID 42, Berater, Beratung und Aufgabe über zwei Initialisierungen. Im regulären Docker-Volume blieben die Anzahlen der vier fachlichen Tabellen gleich. Die SQLite-Fremdschlüsselprüfung lieferte keine Fehler.
- Der Browser-Test mit fiktiven Konten bestätigte Anlage, Bearbeitung, Archivierung, Suche, Reaktivierung, Beraterfilter, Wechsel und Zugriff des neuen Beraters. Details und Grenzen stehen im [Tagebuch](PROJEKTTAGEBUCH.md). Die [Prüfanleitung](README.md) beschreibt die persönliche Abnahme.
- Die Oberfläche kann bereits geladene Daten bis zur nächsten Aktualisierung anzeigen. Das Backend verweigert neue Anfragen unmittelbar nach dem Wechsel. Die Übersicht hat noch keine Seitennavigation für große Bestände. Die Postleitzahlprüfung orientiert sich an deutschen Adressen.
- Vor Azure bleiben HTTPS, Schlüsselverwaltung, vertrauenswürdige Proxy-Konfiguration, Wiederherstellung des letzten Admin-Zugangs und bei anderem Datenbanksystem die angepasste Schreibsperre, Nummernbildung und Suchfunktion offen. Die bisherige Laufzeit ist SQLite.
- Als nächstes das Leserecht an früheren Beratungsnotizen nach Beraterwechsel festlegen und erst danach Gesprächserfassung und Verlauf implementieren.

## Archiv · Authentifizierung und vorherige Entwicklungsstände

## 14.12.2026 – Auftrag 005 · Persönliche Abnahme

Artur bestätigte alle sieben manuellen Prüfschritte zur Anmeldung, Abmeldung und Rollentrennung. Marius’ persönliche Abnahme steht aus. Das [Abnahmeprotokoll](PROJEKTTAGEBUCH.md) ergänzt die automatisierten Tests. Auf Basis von `231acbb` wurde das Dashboard hinter eine Anmeldung gestellt. Der erste Zugang wird ausdrücklich mit `docker compose exec backend flask --app app demo-users` eingerichtet. Siehe [Startanleitung](README.md) und [Rollenmatrix](PROJECT.md).

### API und Sitzungsablauf

| Methode und Pfad | Eingabe oder Rückgabe | Zugriff |
| --- | --- | --- |
| GET `/api/auth/csrf` | `csrf` für den Header `X-CSRF-Token` | Auch vor der Anmeldung |
| POST `/api/auth/login` | `email`, `password` → `user`, neues `csrf` und Cookie | Aktiviertes Konto |
| GET `/api/auth/me` | `user` mit ID, Name, E-Mail, Rolle und Aktivstatus | Eigene Sitzung |
| POST `/api/auth/logout` | Leeres JSON-Objekt, HTTP 204 | Eigene Sitzung |
| POST `/api/auth/change-password` | `current_password`, `new_password`, HTTP 204 | Eigenes Konto |
| GET `/api/users` | `users` ohne Passwort-Hashes | Admin |
| POST `/api/users` | `full_name`, `email`, `password`, optional `role` und `is_active` | Admin |
| PATCH `/api/users/<id>` | Teilmenge von `full_name`, `email`, `role`, `is_active` | Admin |
| POST `/api/users/<id>/reset-password` | `new_password`, HTTP 204 | Admin für andere Konten |

React holt vor jedem Schreibzugriff den CSRF-Wert und sendet JSON mit dem passenden Header. Flask vergleicht den Wert mit der signierten Sitzung. Das Cookie enthält eine zufällige Sitzungskennung. Nur deren SHA-256-Prüfwert steht mit Nutzer-ID und Ablaufzeit in der Sitzungstabelle. Passwort-Hashes erzeugt separat Werkzeug. Beim Logout wird eine Sitzung widerrufen, bei Passwort-, Rollen-, E-Mail- oder Aktivitätsänderungen alle Sitzungen des betroffenen Kontos. Die Oberfläche prüft den Zugang bei erneutem Fensterfokus und regelmäßig alle 30 Sekunden. Das Backend prüft jede geschützte Anfrage sofort.

### Prüfung und Einschränkungen

16 Backend-Tests bestanden in 10,02 Sekunden. Drei Frontend-Tests, Oxlint, Vite-Build, pip-Abhängigkeitsprüfung, Compose-Konfiguration und Nginx-Prüfung erfolgreich. Im isolierten Compose-Projekt funktionierten der Admin- und Beraterablauf im Browser, einschließlich Kontoneuanlage, Deaktivierung und Reaktivierung, Passwortreset, Passwortwechsel und erneuter Anmeldung. Der letzte Proxy-Abgleich wurde anschließend per HTTP geprüft. Das reguläre Projekt lieferte HTTP 200 für die Startseite und ohne Login HTTP 401 für die Profil-API.

Der Admin vergibt beim Reset ein neues Passwort. Ein erzwungener Wechsel beim nächsten Login und ein Wiederherstellungsverfahren für den letzten Administrator sind offen. Die letzte Admin-Rolle wird unter SQLite durch eine vor der Prüfung reservierte Schreibtransaktion geschützt. Bei einem Wechsel auf eine andere Datenbank muss die Sperrstrategie angepasst werden. Die Fehlversuchsgrenzen gelten pro Konto und Quelladresse. Ein gemeinsamer Proxy kann mehrere Nutzer betreffen. Kein Azure- oder echter HTTPS-Test, keine neue Kundenverwaltung. Als Nächstes Rechte für Kundenzuordnungen abstimmen.

### Technische Quellen

Für die Umsetzung herangezogen wurden die [Flask-Hinweise zu Cookies](https://flask.palletsprojects.com/en/stable/web-security/), die [OWASP-Empfehlungen zur Anmeldung](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html) und der [OWASP-Leitfaden zum CSRF-Schutz](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html).

## Archiv · Stand von Auftrag 004 vor Einführung der Anmeldung

**Nachtrag vom 14.12.2026.** Auftrag 004 ist als [231acbb](https://github.com/Artur-Finansea/Finansea-Beraterwelt-Uni/commit/231acbbc93526bf82c2fe0555378e088f0c1ccc8) auf GitHub veröffentlicht. Der isolierte Compose-Start aus dem frischen GitHub-Klon war erfolgreich. Beide Dienste waren gesund, die API lieferte HTTP 200 und das separate Volume enthielt vier leere Tabellen. Die Angaben zum offenen Checkout und Git-Stand im folgenden Bericht beziehen sich auf die Zeit vor der Veröffentlichung. [Prüfprotokoll im Projekttagebuch](PROJEKTTAGEBUCH.md)

**14. Dezember 2026 · Artur und Marius · Internet-Technologien in der Praxis**

Das genehmigte Uni-Projekt ist ein lokal lauffähiger Prototyp. React kann den Flask-Status anzeigen. Für Versicherungsberater fehlt noch der vollständige Ablauf von der Anmeldung bis zur dokumentierten Beratung. **Auftrag 004 ist lokal umgesetzt und getestet.** Beide Dienste laufen unter Docker Desktop. Die [Startanleitung](README.md) beschreibt den Betrieb.

## Git und Zusammenarbeit

Im [Repository](https://github.com/Artur-Finansea/Finansea-Beraterwelt-Uni) gibt es zum Prüfzeitpunkt einen Commit. Artur Akhmetov hat am 12.11.2026 „Initialer Stand der Finansea-Beraterwelt“ veröffentlicht. Lokales `main`, `origin/main` und der direkt mit `git ls-remote --heads origin` abgefragte GitHub-Branch `main` zeigen auf `f3f7c376b8deffe1b6c391b898f2849a96e883d1`. GitHub meldete keine weiteren Branches.

Vor der ersten Bestandsaufnahme gab es keine Änderungen an versionierten Dateien und keine vorgemerkten Änderungen. Nur `package.json` und `package-lock.json` im Hauptordner waren unversioniert. Auf GitHub waren keine weiteren Änderungen von Marius sichtbar. Lokale Arbeit auf seinem Rechner oder in einem Fork lässt sich damit nicht ausschließen. Vor dem nächsten Entwicklungsschritt erneut abgleichen.

## Was der Code bereits leistet

### Backend und Datenbank

`backend/app.py` enthält die Flask-Anwendungsfabrik, SQLAlchemy-Modelle, Routen und das CLI-Kommando `init-db`. Dieses legt fehlende Tabellen in `backend/instance/finansea.db` an. Es führt keine Migration bestehender Tabellen durch. SQLite prüft Fremdschlüssel pro Verbindung. Standardmäßig arbeitet Compose mit einem separaten Volume. Die Spaltennamen aller vier lokalen Tabellen stimmen mit den Modellen überein. Für diesen Abgleich wurden nur Schema-Informationen lesend abgefragt.

| Modell | Bereits abgebildet | Grenze |
| --- | --- | --- |
| `User` | Name, eindeutige E-Mail, Passwort-Hash, Aktivstatus, Rollen `admin` und `berater` | Der Rollenwert allein regelt keinen Zugriff. Login, Sitzungen und Benutzerverwaltung fehlen. |
| `Customer` | Name, E-Mail, Telefon, Pflichtzuordnung zu einem Nutzer, Archivkennzeichen | Keine Kunden-API oder Eingabeoberfläche. Der Fremdschlüssel prüft die Rolle des Nutzers nicht. |
| `Consultation` | Kunde, Berater, Erstgespräch oder Beratung, Termin, Betreff, Notizen und Status | Erfassung und chronologischer Verlauf fehlen. Die zulässige Beraterzuordnung ist fachlich zu klären. |
| `Task` | Titel, Beschreibung, Fälligkeit, Status, Priorität, Ersteller, Zuständiger und optionaler Kunde | Keine Aufgabenverwaltung. Regeln für Status und Priorität sind noch festzulegen. |

Die Datenbank verhindert das Löschen referenzierter Nutzer und von Kunden mit Beratungen. Bei Aufgaben kann der Kundenbezug bei einer Kundenlöschung auf `NULL` gesetzt werden. Das sind Datenbankregeln. Es gibt keine Lösch-Endpunkte.

### Schnittstelle und Oberfläche

- `GET /` liefert einen Begrüßungstext. `GET /api/status` ist der einzige fachlich definierte JSON-Endpunkt. Er liefert `projekt`, `status` und die feste Versionsangabe `1.0`. Er prüft keine Datenbankverbindung. Flask registriert zusätzlich die Standardroute für statische Dateien.
- `frontend/index.html` und `src/main.jsx` starten React im Strict Mode. `src/App.jsx` enthält die einzige eigene React-Komponente. Sie lädt Bootstrap-CSS, ruft den Status ab und zeigt Lade-, Erfolgs- oder Fehlertext. `src/index.css` setzt Mindesthöhe und Mindestbreite.
- Die drei Karten für aktive Kunden, Beratungen und offene Aufgaben zeigen immer **0**, unabhängig vom Datenbestand. Es fehlen Navigation zwischen Fachansichten, Formulare, dynamische Kennzahlen und sämtliche fachlichen API-Aufrufe.

## Auftrag 004 – Architektur und Betrieb

Im Projektstamm entweder `docker-compose up --build` oder `docker compose up --build` ausführen. [Dashboard](http://localhost:8080) und [Status](http://localhost:8080/api/status) teilen sich eine Adresse. Strg+C beendet den Vordergrundbetrieb. Im Hintergrund mit `docker compose stop` anhalten und mit `docker compose start` fortsetzen. Nach `docker compose down` erneut mit `up --build` starten. Das Volume erhalten und auf die Option `-v` verzichten.

- Backend mit Python 3.13 als unprivilegierter Benutzer. Die Tabelleninitialisierung muss vor dem Gunicorn-Start erfolgreich sein. Der Container veröffentlicht keinen Host-Port. Der Statuscheck prüft die HTTP-Erreichbarkeit, keine laufende Datenbankabfrage.
- Node 24 installiert die Abhängigkeiten aus dem Lockfile mit `npm ci`. Nur der fertige Build und die Webserverkonfiguration gelangen ins Nginx-Image. Der Vite-Proxy bleibt für die lokale Entwicklung erhalten.
- Compose wartet auf ein gesundes Backend. Nginx löst den Dienstnamen im internen Docker-Netz auf und reicht den API-Pfad unverändert weiter. Nur das Frontend bindet `127.0.0.1:8080`. Der zweite Healthcheck prüft HTML und API über Nginx.
- `sqlite_data` speichert die Daten unter `/app/instance`. Die optionale Variable `DATABASE_URL` steuert SQLAlchemy. Die getrennten Build-Kontexte schließen lokale Installationen und Datenbanken aus. Es gibt keine Bind-Mounts auf lokale Entwicklungsordner.

## Durchgeführte Prüfungen am 14.12.2026

| Prüfung | Beobachtung |
| --- | --- |
| Docker Desktop 4.102.0, Engine 29.10.1, Linux amd64 | Engine außerhalb der eingeschränkten Ausführungsumgebung erreichbar |
| `docker compose version` und `docker-compose version` | Beide v5.8.1. Beide Varianten von `config -q` erfolgreich |
| `docker compose up --build -d --wait` und `docker-compose up --build -d --wait` | Erster Build und zweiter Start mit Cache erfolgreich. Beide Dienste gesund, nur Frontend-Port veröffentlicht |
| Laufzeitprüfung | Python 3.13.18, Flask-Debug aus, `nginx -t` erfolgreich |
| HTTP und Browser | GET auf / und /api/status jeweils 200. Browser zeigte „Backend läuft erfolgreich“ und alle drei Dashboard-Karten |
| Isolierter Persistenztest | Fiktiven Nutzer im eigenen Compose-Projekt `finansea-test-51f02af7` in `/app/instance/test.db` gespeichert. Nach `restart` und anschließend `up --force-recreate` jeweils die E-Mail per SQLAlchemy erfolgreich geprüft. Testprojekt heruntergefahren, separates Testvolume erhalten |
| `.\backend\.venv\Scripts\python.exe -m pytest backend/tests -q` | 5 von 5 bestanden in 1,79 Sekunden. Status, Tabellen und Fremdschlüssel, Beziehungen, wiederholte Initialisierung und neuer Dateidatenbanktest |
| `pip check` in der virtuellen Umgebung | Keine defekten Abhängigkeiten |
| `npm.cmd run lint --prefix frontend` und `npm.cmd run build --prefix frontend -- --emptyOutDir=false` | Oxlint Exitcode 0, Vite erfolgreich mit 17 Modulen. Container-Build ebenfalls erfolgreich |

Beim ersten Lauf des neuen Tests blockierte eine offene SQLite-Verbindung das Aufräumen unter Windows. Der Test gibt die Sitzung nun vor dem Schließen des Verbindungspools frei. Die isolierte Testdatei des ersten Laufs liegt außerhalb der Anwendungsdatenbank unter `backend/tmpsmgmh2uc/data/test.db` und ist von Git ausgeschlossen.

## Geänderte Dateien

- Neu sind `docker-compose.yml`, `backend/Dockerfile`, `backend/.dockerignore`, `frontend/Dockerfile`, `frontend/.dockerignore` und `frontend/nginx.conf`.
- Angepasst wurden `backend/app.py`, `backend/requirements.txt` und `backend/tests/test_database.py`. Testpasswörter werden zur Laufzeit erzeugt. Die React-Komponenten blieben unverändert.
- Aktualisiert wurden `README.md`, `PROJECT.md`, `ROADMAP.md`, `CHANGELOG.md` und dieser Bericht. Keine Commits oder Pushes. Die zuvor angelegten Projektdokumente sind weiterhin unversioniert.

## Grenzen und nächste Schritte

Der Test erfolgte im lokalen Arbeitsordner mit installierten Entwicklungswerkzeugen. Der Docker-Build verwendet eigene Laufzeiten. Ein zweiter Rechner ohne Python und Node.js und ein frischer GitHub-Checkout wurden nicht getestet. Der veröffentlichte Commit enthält noch keine Docker-Dateien. Die Python-Versionsbereiche und Image-Tags erlauben spätere Updates. Für exakt identische Builds wären feste Paketversionen und Image-Digests erforderlich.

Die doppelte Bootstrap- und Popper-Installation im Hauptordner bleibt unberührt und gehört nicht zur Abgabe. Eine automatisierte React-Testsuite fehlt. Für Azure müssen die Docker-spezifische DNS-Auflösung, interne Adressen, HTTPS und die Speicherstrategie angepasst werden. Eine externe Datenbank benötigt einen Treiber und eine erlaubte Netzwerkverbindung. Es wurde nichts online bereitgestellt.

**Nächster Entwicklungsauftrag** ist die Festlegung der Rechte für `admin` und `berater`, danach Anmeldung, Abmeldung und serverseitige Zugriffstests mit fiktiven Konten. Nach Freigabe und Veröffentlichung den Seminarstart aus einem frischen Checkout wiederholen.
