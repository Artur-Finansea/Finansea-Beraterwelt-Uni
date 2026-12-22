# 008.2b · Altersvorsorgevergleich in der Kundenakte

22.12.2026 · Artur · `feature/altersvorsorge-rechenkern` · Basis `02d28be` auf origin/main

Artur legte in Codex-Auftrag-008.2b.md die Variante C fest. Ziel ist eine geführte Gegenüberstellung von zwei bis fünf Produkten. Codex sicherte die 72 versionierten und neuen, nicht ignorierten Dateien außerhalb des Repositorys und verglich die SHA-256-Prüfsummen einzeln. Ignorierte Laufzeitdaten gehören nicht zu dieser Sicherung. Die uncommittierten 008.2a-Module blieben erhalten. GitHub meldete main und feature/versicherungsspiegel (e679c50), keinen zusätzlichen veröffentlichten Branch. PR #1 und der andere Worktree blieben unverändert. Kein belegter Entwicklungsbeitrag von Marius zu diesem Auftrag.

## Ablauf und Grenzen

Die Finanzanalyse in der Kundenakte öffnet die Vergleichsliste. In der Demo startet „Beispiel laden“ eine ungespeicherte Vorschau. Die sechs Abschnitte halten die Referenz links fest. Auf kleinen Bildschirmen ist die zweite Spalte wechselbar. Eingaben sperren alte Ergebnisse sofort. Eine Anfrage folgt nach 300 ms. Nur die jüngste Antwort darf die Anzeige ändern. Angleichen zeigt Quelle, Ziel und Felder vor der Übernahme. Rückgängig ist bis zur nächsten Bearbeitung verfügbar. Nur ausdrückliches Speichern erzeugt einen Datenbankstand.

Die Kundenansicht benötigt eine Freigabe und erhält über eine eigene Route eine begrenzte Auswahl an Annahmen, Ergebnissen und Warnungen. Belege, Gründe, Autor und interne Buchungen gehören nicht zu dieser Ausgabe. Das Vorführgerät bleibt eine angemeldete Beratersitzung. Es ist kein Kundenportal. Vorlagen sind private Kopien. Für eine geänderte Fassung wird eine weitere Vorlage gespeichert. Als Beleg nur sachliche Tarifquellen ohne Personenbezug eingeben.

Der Adapter übergibt Geld als Dezimaltext, Prozente als Bruchteile und Laufzeiten als Monate an [008.2a-1](../008.2a/Artur.md). Leere Pflichtangaben sperren die Berechnung. Nur das Beispiel setzt ausdrückliche Nullkosten. Monatliche Fälligkeit am Ende bedeutet Einzahlung nach Wertentwicklung und Kapitalgebühr. Gamma und Fondskosten sind nominale Jahressätze. In der Rendite enthaltene Fondskosten entfallen als gesonderter Abzug. Dann bleibt die Gesamtkostensumme offen. Die Eingabemaske deckt fondsgebundene Modelle und ETF ab. Für Bestand braucht es Stichtag, Altvermögen, Übertragungswert und explizite Raten einschließlich Dynamik. Zuzahlungen und Bestandsraten folgen der gewählten Fälligkeit. Finanzierungen verwenden konstante externe Monatsraten und eine belegte Restablösung. Kein Vergleich klassischer Garantien, keine Steuern, Renten oder automatische Empfehlung.

## Technik, Schnittstellen und Vortrag am 21.01.2027

Unter `/api/customers/<cid>/scenarios` liefern GET und POST Liste und Neuanlage. GET und PUT unter der Vergleichs-ID öffnen bzw. ergänzen Versionen. Der Parameter revision dient dem Lesen früherer Stände. Unterrouten sind preview, present und templates. Die Anwendung prüft Sitzung, CSRF, Zuständigkeit, Eigentum und Archivstatus. Bei Beraterwechsel erhält der neue Berater keinen Zugriff auf fremde Vergleiche. Administration kann fremde Stände lesen. Eigentümer können eigene aktive Entwürfe bearbeiten. Die eindeutige Kombination aus Gruppen-ID und Version verhindert konkurrierende Schreibvorgänge. Abgeschlossene Versionen sind in der Anwendung unveränderlich. Das ist keine externe, manipulationssichere Archivierung.

Auszug aus `backend/scenarios.py` für die Präsentation

```python
confirmation = comparison.confirm(reason)
comparison = web.compare(comparison.inputs, confirmation)
```

Der Server berechnet zuerst die Hinweise. Das signierte Prüfergebnis bindet Akte, angemeldete Person, Modellversion, Eingaben und Warnliste. Erst bei Übereinstimmung gelangt die Begründung zum Kern. Bei 130 statt 125 Euro ist die bisherige Bestätigung ungültig. Der Unterschied von 10.800 Euro stammt aus Beiträgen. An diesem Fall lässt sich erläutern, wie sich höhere Einzahlungen von höherem Ertrag unterscheiden.

## Dateien

- Backend · app.py ergänzt scenario_revisions und product_templates über init-db und create_all. auth.py erlaubt für diesen Bereich 64 KiB JSON. scenarios.py kapselt API und Freigabe. retirement/web.py übersetzt die Eingaben und erstellt Ausgaben. tests/test_scenarios.py ergänzt Integrationsfälle. tests/test_auth.py und tests/test_database.py prüfen zusätzlich die neuen Tabellen.
- Frontend · src/Customers.jsx, src/Retirement.jsx, src/RetirementParts.jsx, src/retirement.js, src/retirement.css und tests/retirement.test.js.
- Betrieb · backend/.dockerignore, beide Dockerfiles, docker-compose.demo.yml und .gitattributes. frontend/package.json und frontend/package-lock.json lokal auf LF vereinheitlicht, ohne Änderung an Paketen oder Versionen.
- Dokumentation · README, PROJECT, ROADMAP, CHANGELOG, PROJEKTTAGEBUCH und dieser Bericht.

## Probleme und Lösungen

Die erste Frontend-Prüfung in der Sandbox scheiterte. Außerhalb liefen die Tests durch. Windows löste den Import Retirement zunächst zur gleichnamigen JS-Hilfsdatei auf. Die Dateiendungen sind jetzt explizit. Ein älterer Migrationstest erwartete die bisherige Tabellenmenge. Ein neuer API-Test sandte zunächst die gesamten Monatsdetails zurück und erhielt HTTP 413. Er übergibt jetzt wie das Formular nur Eingaben, Nachweis und Begründung. Die Größenbegrenzung blieb bestehen. Im mobilen Browsertest fehlte zunächst ein eindeutiger Auswahlname. Ein weiterer Prüfschritt musste nach Ergänzung der Aufwandsanzeige zwischen Kapital und Aufwand sowie mobilen Zeilenumbrüchen unterscheiden.

Die ersten Docker-Builds scheiterten bei PyPI und npm an Zertifikatsketten. Eine lokale Zwischenlösung nutzte vorhandene Abhängigkeiten. Für die endgültigen Builds sind bereits erprobte Python- und Node-Basisimages über Digests festgelegt. Einheitliche LF-Zeilenenden erlaubten Wiederverwendung des Build-Caches. Die Zertifikatsprüfung blieb aktiv. Ein komplett kalter Build mit Paketdownload bleibt in dieser Umgebung unbestätigt. Basisimages bei Updates gezielt prüfen und erneuern.

## Technische Nachweise am 22.12.2026

- Python 3.13 aus der vorhandenen Projektumgebung mit isolierten Datenbanken. 72/72 Kernprüfungen, enthalten in 121/121 Backend-Tests. Neue Fälle prüfen Bestätigungsbindung, private Vorlagen, Fremdzugriff, Übergabe, Archiv, CSRF, ältere Stände, Schreibschutz, paralleles Speichern, Migration, fehlende Kosten, Nettoannahmen, Finanzierung und P10.
- 23/23 Frontend-Tests, Oxlint und Vite-Build erfolgreich. Die zusätzlichen Prüfungen decken ausdrückliche Nullen, Kopierumfang, Bestandsgrenzen, verspätete Antworten und Centanzeige ab.
- Reguläre und Demo-Konfiguration mit beiden Compose-Schreibweisen validiert. Reguläre Images gebaut, Kernelimport und Ausschluss von local_demo und Schnelllogin im regulären Image geprüft. Kein produktiver Start, keine Änderung an Ports 8080/8081. Das isolierte Projekt finansea-0082b verwendet 127.0.0.1:8092 und das Volume finansea-0082b_demo_data. Beide Dienste gesund, Modellimport 008.2a-1 im Container bestätigt.
- Edge über Playwright mit 1366 × 850 und 390 × 850 CSS-Pixeln. Keine Messung auf physischer Smartphone-Hardware. Eine frühe Wiederöffnung konnte noch die vorherige Liste auswählen. Die Liste wird beim Schließen verworfen und danach neu geladen. Die Ansichtsschlüssel unterscheiden nun historische und aktuelle Versionen.

| Browserprüfung | Beobachtung |
| --- | --- |
| 100 und 125 Euro über 360 Monate | 9.000 € Mehrbeitrag. Angleichen ergibt zweimal 36.000 €. Rückgängig stellt die Warnung wieder her. |
| Bewusst beibehalten, anschließend 130 Euro | 36.000 und 45.000 € bei jeweils 0 € Ertrag. Nach Änderung erneute Warnung mit 10.800 €. Nach Bestätigung 46.800 € bei B. |
| 12 Monate, je 100 Euro und bei B 120 Euro extern | 1.200 und 1.320 € Aufwand. Beide Verträge enden mit 1.200 €. |
| P10 mit 5 % Dynamik ab Monat 13, Alpha 60 € auf 12 Monate, Beta 2 %, Gamma 1,2 % nominal | 2.460 € Einzahlungen, 135,33 € Gesamtkosten und 2.324,67 € Ablauf. |

Beide Breiten bestanden außerdem Speichern, Wiederöffnung vor und nach Bestätigung, schreibgeschützte Version 1, Kundenansicht ohne internen Grund, Vollbild, Rückkehr, Duplizieren bis fünf Produkte und Referenzwechsel. Bei 390 Pixeln wurde die Alternative gewechselt. Die Prüfung kontrollierte zusätzlich die Dialogbreite.

## Übergabe

[Demo starten und beenden](../../README.md#lokale-vorführung-von-0082b). Für 008.1 gemeinsam Customers.jsx, app.py, auth.py, Backend-Buildliste, Dockerfiles, Tabellentests und zentrale Dokumente abgleichen. Nur eine serverseitig berechtigte, freigegebene Konzeptversion derselben Akte übernehmen. Kein Ersparniswert aus ungeprüften Browserdaten. 008.2c für Diagramme und PDF bleibt offen. Aufgaben und Dashboard bleiben bei Marius. Kein Commit, Push, PR oder Merge zu diesem Stand. Die technische Prüfung durch Codex ersetzt keine persönliche Abnahme. Vor dieser Prüfrunde waren 71 persönliche Prüfungen dokumentiert. Die Rückmeldungen zu 008.2a und 008.2b folgen im Nachtrag.

## 22.12.2026 · Nachtrag 008.2b · Jahresangaben während der Abnahme

Artur bestätigte im Chat die Schritte 1 bis 4 (Beitragswarnung, Angleichen, Rückgängig, bewusstes Beibehalten). Bei Schritt 5 wünschte er Jahre statt Monate, insbesondere für die Bewertungsdauer. Schritt 5 und die Gesamtabnahme bleiben offen.

Codex änderte frontend/src/retirement.js, RetirementParts.jsx, retirement.css und frontend/tests/retirement.test.js. Laufzeit, Beitragsdauer, Bewertungsdauer, Verteilung der Abschlusskosten und Finanzierungsdauer verwenden Jahre mit optionalen Restmonaten. Die Kundenansicht und Übernahmevorschau nutzen dieselbe Einheit. Das Problem angebrochener Jahre löst die Zerlegung in ganze Jahre und Restmonate. Aus retirement.js für den Vortrag etwa 'rest:months%12'. So bleiben alle 1.201 Modellwerte von 0 bis 1.200 Monaten exakt darstellbar. Unveränderte API und Speicherung, keine Migration. Buchungstermine und monatliche Raten behalten ihre fachliche Einheit.

24/24 Frontend-Tests, Lint, Build und Docker-Frontend erfolgreich. Edge mit 1.366 und 390 Pixeln prüfte die Anzeige von 30 Jahren, Warnungen, Angleichung, Kundenansicht, Honorarfall und P10 (2 Jahre, 1 Jahr Verteilung, 2.324,67 € Ablauf). Bewertungsdauer von 1 Jahr und 6 Monaten bei 100 € monatlich und 2,5 % ergab 45 € Alpha. Backend unverändert und in diesem Nachtrag nicht erneut getestet. Weitere Nachweise in PROJECT, ROADMAP, CHANGELOG, PROJEKTTAGEBUCH und berichte/008.2b/Artur.md. Kein Beitrag von Marius zu dieser Anpassung belegt. Keine Veröffentlichung.

## 22.12.2026 · Gemeinsame Prüfrunde 008.2a und 008.2b beendet

Artur bestätigte im Chat die Schritte 1 bis 11 und die Jahresangaben. Nach den Schritten 1 bis 4 folgten die Warnung bei 130 €, Speichern und Wiederöffnen, Versionsschutz, Produktwechsel, externes Honorar, Kostenfall P10 und Kundenansicht mit Vollbild. Auf die Aufgabe zu eigenen Produktvorlagen (Schritt 12) antwortete Artur „keine tests mehr passt alles“. Damit endete die Runde mit positiver Gesamtrückmeldung. Die Durchführung des Vorlagentests und aller separaten Referenzfälle aus 008.2a ist damit nicht einzeln belegt. Keine weiteren Prüfungen angesetzt. Die persönliche Abnahme durch Marius bleibt offen.

## 22.12.2026 · Gemeinsame Veröffentlichung mit 008.2a vorbereiten

Der Rechenkern-Branch basiert direkt auf dem unveränderten origin/main (02d28be). Der veröffentlichte Versicherungsspiegel und die Kopf-Referenz von PR #1 zeigen auf e679c50. Der Vergleich der Git-Referenzen belegt keinen weiteren veröffentlichten Entwicklungsbranch oder PR von Marius. Lokale Arbeit anderer Personen und der Reviewstatus sind daraus nicht ersichtlich.

Drei-Wege-Vergleich der Dateien mit gemeinsamer Basis 02d28be, ohne Änderung eines Branches. Bei späterer Integration von 008.1 sind voraussichtlich zehn Dateien manuell abzugleichen.

- Im Backend beide Modulimporte und Registrierungen in app.py, alle benötigten Dateien im Dockerfile und beide Tabellensätze in tests/test_auth.py sowie tests/test_database.py erhalten.
- In frontend/src/Customers.jsx Versicherungsverträge und Finanzanalyse gemeinsam erreichbar halten. Die Registerkarten für beide Bereiche dürfen nicht als geplant erscheinen.
- In CHANGELOG.md, PROJECT.md, PROJEKTTAGEBUCH.md, README.md und ROADMAP.md beide Entwicklungen berücksichtigen. Tagebuchnachträge vollständig erhalten.
- backend/.dockerignore und backend/auth.py überschneiden sich ohne Textkonflikt. Die Docker-Dateiauswahl und die unterschiedlichen Größenlimits der Anfragen bei der Integration gemeinsam kontrollieren.

Das ist eine Prognose für die spätere Integration. Es wurde kein Konflikt aufgelöst. Die Berechnung verwendet weiterhin keine Daten aus 008.1.
