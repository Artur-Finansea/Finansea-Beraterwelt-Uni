# Änderungsprotokoll

## 14.12.2026 – Auftrag 005 · Anmeldung und Benutzerverwaltung

- Artur hat alle sieben manuellen Prüfungen bestanden. Marius’ persönliche Abnahme steht aus.

- Sitzungen, CSRF-Prüfung, Fehlversuchslimits und serverseitige Rollenprüfung eingeführt. Zwei zusätzliche Tabellen speichern Sitzungen und Fehlversuche.
- Konto-API und React-Oberfläche für Anmeldung, Profil, Passwortwechsel und Administration ergänzt. Keine öffentliche Registrierung oder physische Kontolöschung.
- Interaktiven Befehl `demo-users` für drei fiktive Konten hinzugefügt. Bestehende Konten bleiben unverändert.
- 16 Python- und drei Frontend-Tests bestanden. Lint, Build, Browserablauf und Compose-Start geprüft. Einzelheiten im [Projekttagebuch](PROJEKTTAGEBUCH.md).

## 14.12.2026 – Auftrag 004 veröffentlicht

- [231acbb](https://github.com/Artur-Finansea/Finansea-Beraterwelt-Uni/commit/231acbbc93526bf82c2fe0555378e088f0c1ccc8) auf GitHub bestätigt. Build und Start aus einem frischen Klon mit isoliertem Compose-Projekt erfolgreich. Einzelheiten im [Projekttagebuch](PROJEKTTAGEBUCH.md).

## 14.12.2026 – Abnahme und Commit-Vorbereitung

- Auftrag 004 akzeptiert. Ausschlüsse für die npm-Dateien im Projektstamm und SQLite-Begleitdateien ergänzt.
- Prüfung der vorgemerkten Dateien und getrennte Freigaben für Commit und Push in den Entwicklungsregeln festgehalten.

## 14.12.2026 – Projekttagebuch

- Fortlaufende Dokumentation in [AGENTS.md](AGENTS.md) verbindlich geregelt und in der Roadmap verlinkt.
- [Projekttagebuch](PROJEKTTAGEBUCH.md) mit Rückblick auf den ersten Commit, die Bestandsaufnahme und Auftrag 004 sowie dem aktuellen Dokumentationsauftrag angelegt.

## 14.12.2026 – Auftrag 004, lokal ohne Commit

- Compose-Start mit zwei Diensten, internem Netz, lokaler Portbindung, Healthchecks und SQLite-Volume eingerichtet.
- Python 3.13 und Gunicorn starten nach der Tabelleninitialisierung. `DATABASE_URL` ermöglicht die Datenbankauswahl. React wird mit `npm ci` gebaut und über Nginx einschließlich API-Proxy ausgeliefert.
- Build-Kontexte eingeschränkt, Testpasswörter auf Zufallswerte umgestellt und einen Test für den Neustart mit eigener SQLite-Datei ergänzt.
- Beide Compose-Schreibweisen, Browser, HTTP, Neustart und Neuerstellung mit separatem Testvolume erfolgreich geprüft. Fünf Python-Tests, Lint und Build erfolgreich. Startanleitung, Architektur, Roadmap und Übergabe aktualisiert.

## 14.12.2026 – Lokale Dokumentation, noch ohne Commit

- Entwicklungsregeln, Projektkonzept, Roadmap, dieses Änderungsprotokoll und [Übergabebericht](ENTWICKLUNGSBERICHT.md) angelegt.
- GitHub-Stand, Quellcode, Datenbankschema und doppelte npm-Installation geprüft. Vier Backend-Tests, Abhängigkeitsprüfung, Lint und Build erfolgreich.
- Anwendungscode und Abhängigkeiten unverändert gelassen.

## 12.11.2026 – Initialer Stand der Finansea-Beraterwelt

Einziger zum Prüfzeitpunkt veröffentlichter Commit [f3f7c37](https://github.com/Artur-Finansea/Finansea-Beraterwelt-Uni/commit/f3f7c376b8deffe1b6c391b898f2849a96e883d1) von Artur Akhmetov.

- Flask-Anwendung mit Startseite und JSON-Status bereitgestellt.
- SQLite und Flask-SQLAlchemy mit Nutzern, Kunden, Gesprächen und Aufgaben eingerichtet. Tabelleninitialisierung und vier Backend-Tests hinzugefügt.
- React-Dashboard mit Bootstrap, Statusabfrage, drei statischen Kennzahlen und Vite-Proxy hinzugefügt.
- Lokale Startanleitung, Abhängigkeiten, Lint-Konfiguration und Git-Ausschlüsse aufgenommen.
