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

Die genauen Rechte beider Rollen sind noch festzulegen. Ein Vorschlag für die Planung ist, dass Administratoren Konten verwalten und Berater nur eigene Kunden sowie zugewiesene Aufgaben sehen. Vor der Umsetzung klären, wie Kundenübergaben, historische Gespräche und Aufgaben anderer Berater behandelt werden und ob Administratoren Kundendaten sehen dürfen.

## Technischer Rahmen

- React und Bootstrap bilden die HTML-Oberfläche. Der Browser ruft relative REST-Pfade unter `/api` auf und verarbeitet JSON. Lokal leitet Vite diese Anfragen an Flask auf Port 5000 weiter.
- Flask übernimmt Geschäftslogik, Eingabeprüfung und Berechtigungen. SQLAlchemy verbindet die Python-Modelle mit SQLite. Ein Nutzer kann Kunden betreuen und Gespräche führen. Jede Beratung hat einen Kunden und einen Berater. Aufgaben haben einen Ersteller und einen Verantwortlichen.
- Docker Compose veröffentlicht Nginx auf localhost:8080. Nginx leitet `/api` intern an Gunicorn weiter. SQLite liegt in einem eigenen Volume. Für Azure sind DNS, HTTPS, persistenter Speicher und die Konfiguration über `DATABASE_URL` separat zu planen. Siehe [Betriebsanleitung](README.md).
- Git und [GitHub](https://github.com/Artur-Finansea/Finansea-Beraterwelt-Uni) dienen der Zusammenarbeit. Entwicklungsregeln stehen in [AGENTS.md](AGENTS.md).

## Abnahme

Der Start soll ohne manuelle Python- oder npm-Installation auf dem Host funktionieren. Mit fiktiven Konten sollen Anmeldung, Kundenanlage, Gespräch, Historie, Aufgabe und aktualisierte Kennzahlen zusammen demonstrierbar sein. Tests sollen auch direkte unberechtigte API-Aufrufe abdecken. Der lokale Entwicklungsstart steht in der [README](README.md), der tatsächliche Stand in der [Roadmap](ROADMAP.md).
