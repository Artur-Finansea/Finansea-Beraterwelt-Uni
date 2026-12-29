# Finansea-Beraterwelt

Artur und Marius entwickeln im Modul „Internet-Technologien in der Praxis“ eine webbasierte Plattform für Versicherungsberater. Der Professor hat das Thema genehmigt. Das Uni-Projekt bleibt von der bestehenden Finansea-Homepage getrennt und verwendet ausschließlich fiktive Kundendaten.

## Ziel und Anforderungen

Nach der Anmeldung soll ein Berater anstehende Arbeit überblicken, einen Kunden auswählen, Erstgespräche und Folgeberatungen dokumentieren und zugehörige Aufgaben nachverfolgen können.

| Bereich | Ziel für die Anwendung |
| --- | --- |
| Anmeldung und Benutzerverwaltung | Anmelden, abmelden und Konten mit den Rollen `admin` und `berater` verwalten. Flask kontrolliert Zugriffe. |
| Dashboard | Aktive Kunden, Beratungen und offene Aufgaben aus den zugänglichen Daten zählen. |
| Kunden | Kunden anlegen, finden, bearbeiten, einem Berater zuordnen und archivieren. |
| Gespräche | Erstgespräch und Beratung mit Termin, Betreff, Notizen und Status erfassen. |
| Historie | Gespräche pro Kunde zeitlich geordnet anzeigen. |
| Aufgaben | Aufgaben mit Zuständigkeit, Frist, Priorität und Status verwalten. Ein Kundenbezug ist optional. |
| Uni-Abgabe | Aus einem frischen Checkout mit `docker-compose up --build` starten. |
| Onlinebetrieb | Später auf Microsoft Azure bereitstellen und über `beraterwelt.finansea.de` anbinden. |

## Rechte und Anmeldung ab Auftrag 005

Authentifizierung beantwortet die Frage, wer angemeldet ist. Flask prüft beim Login die E-Mail-Adresse, den Passwortnachweis und den Aktivstatus. Autorisierung legt fest, was dieses Konto tun darf. Flask liest dafür bei geschützten Anfragen die Sitzung und den Nutzer aus der Datenbank.

| Aktion | Berater | Administrator |
| --- | --- | --- |
| Dashboard, eigenes Profil und eigenes Passwort ändern | Ja | Ja |
| Konten auflisten, anlegen, bearbeiten, deaktivieren oder reaktivieren | Nein | Ja |
| Passwort eines anderen Kontos zurücksetzen | Nein | Ja |
| Letzten aktiven Administrator deaktivieren oder herabstufen | Nein | Nein |
| Öffentliche Registrierung oder Konten physisch löschen | Nein | Nein |

Die gemeinsame Browseradresse von React und Flask ermöglicht die Anmeldung mit einem HttpOnly-Cookie. Eine serverseitige Sitzung lässt sich gezielt widerrufen, auch bei mehreren Browsern. Der Browser speichert keine Anmeldedaten im LocalStorage. Werkzeug erzeugt für jedes Passwort einen gesalzenen Hash. Der zufällige Salt sorgt dafür, dass gleiche Passwörter unterschiedliche gespeicherte Werte ergeben. Zur Prüfung wird der eingegebene Wert mit den gespeicherten Verfahrensparametern geprüft. Eine Entschlüsselung ist nicht erforderlich.

## Lokaler Demo-Modus für Entwicklung und Abnahme

Im Normalbetrieb auf Port 8080 bleibt die Passwortprüfung erforderlich. Die separate lokale Instanz auf Port 8081 erlaubt ausschließlich die Schnellwahl der drei fiktiven Konten. Der Schnelllogin ersetzt in dieser Instanz nur den Passwortnachweis. Dieselbe Sitzungsfunktion und dieselben Rollen- und Objektprüfungen wie im regulären Betrieb bestimmen weiterhin alle Zugriffe.

Ein eigener Projektname trennt Container und Netzwerke. Ein eigenes Datenvolume, ein anderer Cookie-Name und ein separater zufälliger Signaturschlüssel trennen Daten und Sitzungen. Die zusätzliche Tabelle `demo_accounts` bindet jedes Kürzel an genau eine Benutzer-ID. E-Mail, Aktivstatus und erwartete Rolle müssen bei jedem Schnelllogin weiterhin passen. Für einen Test der echten Passwortanmeldung ist der reguläre Betrieb vorgesehen.

## Digitale Kundenakte ab Auftrag 006

Eine Kundenakte gehört genau einem zuständigen Nutzer. Neue Zuordnungen erfordern einen aktiven Berater. Admins sehen und bearbeiten alle Kunden, auch archivierte, und müssen bei Anlage den Berater wählen. Berater dürfen nur eigene Kunden lesen, anlegen, bearbeiten, archivieren und reaktivieren. Der Server übernimmt ihre ID aus der Sitzung. Die Kundennummer ist unabhängig vom Betreuer.

Beim Wechsel ändert sich `customers.advisor_id`. Eine Zeile in `advisor_changes` verbindet die Kunden-ID mit bisherigem und neuem Berater, dem ausführenden Admin und dem Zeitpunkt. Frühere Beratungen behalten ihre eigene Berater-ID. Aufgaben bleiben ihren bisherigen Nutzern zugewiesen. Für Erstgespräche gelten die folgenden Regeln. Für Folgeberatungen gilt die Regel aus 008. Aufgabenrechte sind noch festzulegen.

Vor- und Nachname sind Pflicht. Anrede, Geburtsdatum, E-Mail, Festnetz, Mobilfunk und die Anschrift mit Straße, Hausnummer, fünfstelliger PLZ und Wohnort sind optional. Die PLZ ist Text, damit führende Nullen erhalten bleiben. Das Dashboard zählt nur aktive Akten des jeweils erlaubten Bestands.

## Interaktives Erstgespräch ab Auftrag 007

Das Erstgespräch verbindet Präsentation, strukturierte Gesprächsführung, persönliche Szenarien und Dokumentation. Es beginnt in der aktiven Kundenakte. Die drei Phasen Kennenlernen, Situation verstehen und Nächste Schritte sind frei navigierbar. Kundenziele und Erwartungen werden einmal erfasst und am Ende wieder aufgegriffen. Die vollständige Bestandsaufnahme und konkrete Vertragsprüfung folgen erst nach der Entscheidung über eine Zusammenarbeit.

Die Finanzhaus-Bewertungen dienen zur Orientierung. Es gibt keine automatische Produktauswahl oder vollständige DIN-Bedarfsanalyse. Die [Modellannahmen und Quellen](ENTWICKLUNGSBERICHT.md) gelten für die dokumentierten Vergleichsrechnungen. Nur fiktive Angaben, keine Gesundheitsdaten.

Ein Entwurf gehört seinem ursprünglichen Autor und der Kundenakte. Nur bei aktueller Zuständigkeit darf ein Berater seinen Entwurf fortsetzen. Nach einer Übergabe erhält der neue Berater ausschließlich ausdrücklich freigegebene Inhalte abgeschlossener Gespräche sowie deren Zuordnungsdaten. Frühere interne Notizen, abgebrochene Gespräche und fremde Entwürfe bleiben ihm verborgen. Der bisherige Berater verliert den normalen Zugriff. Admins können alle Gespräche lesen und Entwürfe bearbeiten. Abgeschlossene und abgebrochene Gespräche sind für alle schreibgeschützt.

Die Präsentation läuft innerhalb der angemeldeten Sitzung. Eine explizite Feldauswahl begrenzt die gezeigten Daten. Ein eigener synchronisierter Bildschirm bleibt eine Erweiterung.

## Weiterführende Beratung und Historie ab Auftrag 008

Die Kundenakte verbindet Übersicht, Stammdaten und Beratungshistorie. Für weitere Gespräche stehen Bestandsaufnahme, Bedarfsanalyse, Ergebnisgespräch, Vertragsberatung, Jahresgespräch und Sonstiges Kundengespräch bereit. Die angemeldete Person wird als Autor erfasst. Der Verlauf ordnet Erstgespräche und Beratungen nach Termin und ist zusätzlich über das Hauptmenü erreichbar.

Die letzte zeitlich passende abgeschlossene Erstberatung mit Freigabe dient als Quelle. Ziele, Erwartungen und finanzielle Sicherheit werden soweit freigegeben als Wünsche übernommen. Prüfthemen und Vereinbarungen werden separat vorbelegt. Weitere freigegebene Ergebnisse bleiben über den Quellenverweis einsehbar. Änderungen in der Beratung wirken sich nicht auf die Quelle aus.

Geplante Beratungen und Entwürfe können gespeichert und fortgesetzt werden. Abschlüsse und Abbrüche sind endgültig. Nachträge zu Abschlüssen bleiben als eigenständige Einträge erhalten. Ein Beraterwechsel entzieht dem Vorgänger den Aktenzugriff. Für Nachfolger sind nur ausdrücklich freigegebene Abschlüsse und die dafür freigegebenen Nachträge sichtbar. Die Freigabe einer Folgeberatung umfasst Anlass und fachliche Felder. Interne Notizen, private Nachträge fremder Autoren und die interne Quellenansicht bleiben ausgenommen. Admins behalten den Gesamtzugriff.

### Von Artur bestätigte Erweiterungen

| Auftrag | Bereich der Akte | Künftige Integration |
| --- | --- | --- |
| 008.1 Versicherungsspiegel | Versicherungsverträge | Verträge einem Kunden zuordnen und mit der Bestandsaufnahme verknüpfen |
| 008.2 Altersvorsorgevergleich nach funktionalem Vorbild von Honorarkonzept | Finanzanalyse | Zulässige Ausgangswerte für eigenständige Vergleiche übernehmen und Berechnungsstände zuordnen |
| 008.3 Beratungsdokumentation mit PDF-Ausgabe | Beratungsdokumentation | Freigegebene Gesprächsstände und zulässige Nachträge für eine nachvollziehbare Ausgabe auswählen |

008.4 verbindet Versicherungsverträge und Finanzanalyse über dieselbe Kundenakte. Beide Werkzeuge behalten eigene Versionen und Freigaben. 008.3 und 009 bleiben separate Aufträge.

### Versicherungsspiegel und Optimierung ab 008.1

Die Akte und Folgeberatungen öffnen denselben Versicherungsbestand. Der Berater erfasst Verträge und Leistungen, bewertet sie und vergleicht mehrere versionierte Konzepte. Kundenentscheidung, Annahme durch den Versicherer und tatsächliche Umsetzung sind getrennt. Nur manuelle Bestandspflege verändert Verträge. Unbekannte Beträge kennzeichnen unvollständige Summen.

Kundenansicht und PDFs verwenden eine definierte Feldauswahl. Nach Beraterwechsel bleiben private Notizen geschützt. Nur freigegebene Schlussstände fremder Konzepte sind für Nachfolger sichtbar. Das illustrative Sparbeispiel und die beiden Übersichts-PDFs haben einen engeren Umfang als 008.2 und 008.3. [Details und Grenzen](berichte/008.1/Artur.md).

### 008.2a · Finanzmathematischer Rechenkern

Der eigenständige Python-Kern vergleicht synthetische Zahlungspläne, interne Kosten und externe Honorare. Ein Monatsprotokoll erklärt Ablaufkapital vor Steuern, reale Kaufkraft, Kundenaufwand und geldgewichtete Jahresrendite. Unterschiede bei Sparraten, Zahlungszeitpunkten, Aufwand und Marktannahmen verlangen eine bewusste Bestätigung. Unbekannte Angaben bleiben sichtbar. 008.2b bindet den Kern an die Kundenakte an. Die Verknüpfung mit einer freigegebenen Konzeptversion des Versicherungsspiegels bleibt offen. [Modell und Grenzen](berichte/008.2a/Artur.md)

## Technischer Rahmen

- React und Bootstrap bilden die HTML-Oberfläche. Der Browser ruft relative REST-Pfade unter `/api` auf und verarbeitet JSON. Lokal leitet Vite diese Anfragen an Flask auf Port 5000 weiter.
- Flask übernimmt Geschäftslogik, Eingabeprüfung und Berechtigungen. SQLAlchemy verbindet die Python-Modelle mit SQLite. Ein Nutzer kann Kunden betreuen und Gespräche führen. Jede Beratung hat einen Kunden und einen Berater. Aufgaben haben einen Ersteller und einen Verantwortlichen.
- Docker Compose veröffentlicht Nginx auf localhost:8080. Nginx leitet `/api` intern an Gunicorn weiter. SQLite liegt in einem eigenen Volume. Für Azure sind DNS, HTTPS, persistenter Speicher und die Konfiguration über `DATABASE_URL` separat zu planen. Siehe [Betriebsanleitung](README.md).
- Git und [GitHub](https://github.com/Artur-Finansea/Finansea-Beraterwelt-Uni) dienen der Zusammenarbeit. Entwicklungsregeln stehen in [AGENTS.md](AGENTS.md).

## Abnahme

**Stand 29.12.2026.** [008.2c](ABNAHME-008.2c.md) bleibt für Artur offen. Die [persönliche Prüfung von 008.2d](ABNAHME-008.2d.md) hat Artur übersprungen. Für beide Aufträge kommen keine persönlich bestätigten Schritte hinzu.

Artur hat 005, 006, 006.1, [007](ABNAHME-007.md), [008](ABNAHME-008.md) und [008.1](ABNAHME-008.1.md) mit 71 bestandenen manuellen Prüfungen abgenommen. Mit den elf bestätigten Schritten von 008.2a/b und den [zehn von 008.4](ABNAHME-008.4.md) sind es 92. Die Vertragsanzeige verwendet Einzahl und Mehrzahl und trennt nur vorhandene Angaben. Marius’ persönliche Abnahmen stehen aus. Das [Projekttagebuch](PROJEKTTAGEBUCH.md) enthält das Protokoll.

Der Start soll ohne manuelle Python- oder npm-Installation auf dem Host funktionieren. Mit fiktiven Konten sollen Anmeldung, Kundenanlage, Gespräch, Historie, Aufgabe und aktualisierte Kennzahlen zusammen demonstrierbar sein. Tests sollen auch direkte unberechtigte API-Aufrufe abdecken. Der lokale Entwicklungsstart steht in der [README](README.md), der tatsächliche Stand in der [Roadmap](ROADMAP.md).

## 008.2b · Geführter Altersvorsorgevergleich

Die Kundenakte verbindet sechs geführte Schritte mit zwei bis fünf Produktspalten. Berechnung ausschließlich im Python-Modell 008.2a-1. Getrennte Konten für Vertrag und externen Aufwand, Pflicht zur Begründung abweichender Vergleichsgrundlagen, private Tarifvorlagen, versionierte Entwürfe und schreibgeschützte Abschlüsse. Kundenansicht nach expliziter Freigabe mit begrenzten Daten. [Details und Grenzen](berichte/008.2b/Artur.md)

Dauern im Vorsorgevergleich werden in Jahren mit optionalen Restmonaten erfasst. Monatsgenaue Zahlungspläne und die gespeicherten Zeiteinheiten bleiben erhalten.

## 008.2c · Kundenpräsentation und PDF

[Übersicht, geführte Kundenansicht und A4-Bericht](berichte/008.2c/Artur.md) verwenden dieselben freigegebenen Modellwerte. Jahresverlauf, Beitrag, Kosten, Kundenertrag und Kaufkraft bleiben getrennt. Bis zu zwei zusätzliche Marktannahmen verändern keine gespeicherte Version. Die allgemeine Beratungsdokumentation bleibt Auftrag 008.3.

## 008.2d · Interaktive Beratung

Die Ergebnisübersicht trennt Einzahlungen, Anfangsvermögen, direkten Aufwand, Endkapital, Ertrag und Kaufkraft. Die Simulation verändert im Arbeitsspeicher Rendite, Inflation, Sparrate oder Laufzeit für ausgewählte Varianten. Bei Bestand bleiben Beitragsplan und Laufzeit erhalten. Die Annahmen des Vertrags und das Datum bleiben nachvollziehbar. Im Kundengespräch werden nur ausdrücklich freigegebene Ergebnisse gezeigt.

Zum Nachweis des Zinseszinseffekts wird jeder Vertrag ab dem Stichtag mit seinem eigenen Verlauf ohne separat bezifferte interne Abzüge verglichen. Enthaltene Fondskosten bleiben in der Marktrendite. Externe Zahlungen und Restablösung werden gesondert behandelt. Der Rechenkern 008.2a-1, die Datenbank und die bisherige optionale Szenarienseite bleiben erhalten. [Details](berichte/008.2d/Artur.md)

## 008.3 · Beratungsdokumentation

Ein zuständiger Berater kann ein Gespräch derselben Akte in vier Schritten dokumentieren. Freigegebene Ziele, ausgewählte Vertragsmerkmale und ausdrücklich ausgewählte Ergebnisse eigener abgeschlossener Vergleiche ergänzen die manuelle Eingabe. Die Vorschau zeigt eine statische PDF. Nach Prüfung wird die Endfassung samt Datei gespeichert. Korrekturen erfolgen über verknüpfte neue Versionen. Beim Beraterwechsel bleiben fremde Entwürfe privat. Nur ausdrücklich freigegebene Endfassungen sind übertragbar. Kein Administratorzugriff, kein Versand und keine Signaturfunktion. [Entscheidungen und Grenzen](berichte/008.3/Artur.md)
