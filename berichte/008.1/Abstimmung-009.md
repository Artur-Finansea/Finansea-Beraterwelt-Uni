# Abstimmung mit Marius · Von 008.1 zur Aufgabe in 009

**Entwurf vom 16.12.2026. Rückmeldung ausstehend.** Dieser Vorschlag reserviert keine Route in 009. Es werden derzeit weder Aufgaben erzeugt noch Daten an andere Personen gesendet.

## Vorschlag für die gemeinsame Entscheidung

Artur liefert nach expliziter Auswahl einer angenommenen Maßnahme einen Verweis auf ihren unveränderlichen Stand. Marius öffnet damit ein vorausgefülltes, noch ungespeichertes Aufgabenformular. Beispiel mit fiktiven IDs für eine Wechselanfrage.

```json
{
  "customer_id": 17,
  "source": {"kind":"insurance", "plan_id":4, "version":3, "position":1},
  "title": "Annahmestand beim Versicherer prüfen"
}
```

- `position` zählt ab 1 in `actions` der gespeicherten Version. Die Reihenfolge der Vergleichszeilen kann abweichen. Die Version ist Teil der Referenz.
- 008.1 prüft die Quelle serverseitig über dieselben Regeln wie `GET /api/customers/17/contracts/plans/4/3`. Die Übergabe erfordert einen sichtbaren aktuellen Schlussstand, die Entscheidung „Angenommen“ und keine bereits dokumentierte Umsetzung. Keine freie Übergabe von Tarifdaten, Notizen, Personenangaben, Bewertungen oder Gesprächsinhalten.
- 009 prüft vor Anlage und späterem Öffnen selbst Sitzung, aktive Akte, Bearbeitungsrecht, Zuweisung und Sichtbarkeit der Quelle. Der Browser liefert keinen vertrauenswürdigen Autor. Fälligkeit, Priorität und Zuständigkeit wählt die berechtigte Person. Erst „Speichern“ legt die Aufgabe an.
- Offene Annahme durch den Versicherer erlaubt eine Prüfaufgabe. Daraus folgt keine Kündigung. Eine erledigte Aufgabe verändert keinen Vertrag.
- Gegen doppelte Übernahme dieselbe Quelle bei wiederholtem Klick erkennen. Kein Zugriff über eine alte Aufgabe nach Verlust der Kundenberechtigung.

## Rückfragen an Marius

1. Kann 009 diesen optionalen Quellenverweis abbilden oder bevorzugst du eine eigene Zuordnungstabelle?
2. Soll es mehrere Aufgaben pro Maßnahme geben? Wie unterscheiden wir sie bei wiederholtem Klick?
3. Was sehen bisherige Bearbeiter nach Beraterwechsel oder Archivierung? Wer entscheidet über eine Neuzuweisung?
4. Welche Aufgaben zählt 010 als offen? Soll ein gesperrter Quellenverweis die Zählung beeinflussen?

Die Antwort und die vereinbarten Prüfbeispiele hier als Nachtrag festhalten. Gemeinsame Änderungen erst nach Abstimmung vornehmen.
