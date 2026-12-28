# Übergabe an Marius · Stand 28.12.2026

Artur hat [10/10 Schritte](../../ABNAHME-008.4.md) bestätigt, insgesamt 92. Vertragsanzahl und Trennzeichen sind korrigiert. Die Nachprüfung umfasst 129 Backend- und 30 Frontend-Tests. Deine persönliche Abnahme steht aus.

Der gemeinsame Stand 008.4 ist nur lokal im laufenden Merge auf integration/beraterwelt-008. Auf GitHub ist main weiter 02d28be. Bis zum geprüften Pull Request gibt es keine veröffentlichte gemeinsame Basis. Vor Branch-Anlage Remote erneut prüfen und die Basis mit Artur abstimmen. [Integrationsbericht und Prüfanleitung](Artur.md).

## 009 · Aufgabenverwaltung

Marius verantwortet API und Oberfläche. Vorschlag für die gemeinsame Entscheidung sind /api/tasks und /api/tasks/{id}. Das vorhandene Task-Modell enthält bereits Ersteller, Zuständigkeit, Frist, Priorität, Status und optionalen Kundenbezug. Ersteller aus der Sitzung ableiten. Aus der Akte nur die Kunden-ID übergeben und den Zugriff serverseitig kontrollieren. Für den Einstieg in Customers.jsx den Eintrag Aufgaben erst bei fertiger Integration aus der Menge planned entfernen. Spiegel und Vergleich getrennt lassen.

Vorab klären, was Ersteller, zuständige Person und Administrator nach Übergabe oder Archivierung einer Akte weiterhin lesen und ändern dürfen. Eine Aufgabenzuordnung allein darf keinen Aktenzugriff gewähren. Ohne gemeinsame Freigabe weder private Notizen und Vorlagen noch nicht freigegebene Konzepte übernehmen. Keine automatische Aufgabenerstellung aus Verträgen oder Szenarien vereinbart.

## 010 · Dashboard und Kennzahlen

Marius verantwortet die Kennzahlen. Vorschlag für GET /api/dashboard sind active_customers, visible_consultations und open_tasks. Vorher offene Status, Fälligkeit, Zeitzone, Archivfilter und kundenlose Aufgaben definieren. Dieselben Rechte und Filter wie in den Listen anwenden. Versionen eines Konzepts oder Vergleichs nicht mehrfach als Gespräche zählen. Keine privaten Detailtexte übertragen.

## Gemeinsam vor Änderungen prüfen

- Artur betreut 008.1, 008.2 und 008.3. Änderungen an backend/app.py, auth.py, Dockerfile, .dockerignore, App.jsx, Customers.jsx, History.jsx, api.js, index.css und Migrationen vorher aufteilen. Neue Module möglichst separat halten.
- 17 reguläre Tabellen, in der Demo eine zusätzliche. Das vorhandene Aufgabenmodell gehört bereits zu den 17. Neue Spalten brauchen eine additive Migration. Für einen späteren Stand den historischen Integrationstest bewusst um neue Tabellen und Routen erweitern.
- Tests mit Administrator, beiden Beratern, unberechtigtem Direktzugriff, Wechsel, Archivierung, kundenloser Aufgabe und Abgleich Liste gegen Zähler vorsehen. Keine Demo-Daten in reguläre Volumes übertragen.
- Je Auftrag eigener Feature-Branch und eigener Bericht unter berichte/009/Marius.md bzw. berichte/010/Marius.md. Nur tatsächlich ausgeführte Beiträge und Abnahmen dokumentieren. Gegenseitiges Review per Pull Request. Diese Übergabe ist noch keine bestätigte Absprache.
