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

Beim Wechsel ändert sich `customers.advisor_id`. Eine Zeile in `advisor_changes` verbindet die Kunden-ID mit bisherigem und neuem Berater, dem ausführenden Admin und dem Zeitpunkt. Frühere Beratungen behalten ihre eigene Berater-ID. Aufgaben bleiben ihren bisherigen Nutzern zugewiesen. Die späteren Leserechte an Gesprächsnotizen und Aufgaben sind gesondert zu klären.

Vor- und Nachname sind Pflicht. Anrede, Geburtsdatum, E-Mail, Festnetz, Mobilfunk und die Anschrift mit Straße, Hausnummer, fünfstelliger PLZ und Wohnort sind optional. Die PLZ ist Text, damit führende Nullen erhalten bleiben. Das Dashboard zählt nur aktive Akten des jeweils erlaubten Bestands.

## Technischer Rahmen

- React und Bootstrap bilden die HTML-Oberfläche. Der Browser ruft relative REST-Pfade unter `/api` auf und verarbeitet JSON. Lokal leitet Vite diese Anfragen an Flask auf Port 5000 weiter.
- Flask übernimmt Geschäftslogik, Eingabeprüfung und Berechtigungen. SQLAlchemy verbindet die Python-Modelle mit SQLite. Ein Nutzer kann Kunden betreuen und Gespräche führen. Jede Beratung hat einen Kunden und einen Berater. Aufgaben haben einen Ersteller und einen Verantwortlichen.
- Docker Compose veröffentlicht Nginx auf localhost:8080. Nginx leitet `/api` intern an Gunicorn weiter. SQLite liegt in einem eigenen Volume. Für Azure sind DNS, HTTPS, persistenter Speicher und die Konfiguration über `DATABASE_URL` separat zu planen. Siehe [Betriebsanleitung](README.md).
- Git und [GitHub](https://github.com/Artur-Finansea/Finansea-Beraterwelt-Uni) dienen der Zusammenarbeit. Entwicklungsregeln stehen in [AGENTS.md](AGENTS.md).

## Abnahme

Artur hat Auftrag 005 persönlich mit sieben bestandenen Prüfungen abgenommen. Marius’ persönliche Abnahme steht aus. Das [Projekttagebuch](PROJEKTTAGEBUCH.md) enthält das Protokoll.

Der Start soll ohne manuelle Python- oder npm-Installation auf dem Host funktionieren. Mit fiktiven Konten sollen Anmeldung, Kundenanlage, Gespräch, Historie, Aufgabe und aktualisierte Kennzahlen zusammen demonstrierbar sein. Tests sollen auch direkte unberechtigte API-Aufrufe abdecken. Der lokale Entwicklungsstart steht in der [README](README.md), der tatsächliche Stand in der [Roadmap](ROADMAP.md).
