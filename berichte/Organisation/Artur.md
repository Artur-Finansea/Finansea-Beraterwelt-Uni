# 16.12.2026 – Organisation der parallelen Entwicklung – Artur

Artur meldete die Übergabe an Marius und legte im Auftrag die Zuständigkeiten sowie die Git-Regeln fest. Codex prüfte den Stand, untersuchte gemeinsame Dateien und erstellte die Dokumentation. Für Marius wird hier kein eigener Entwicklungsbeitrag beansprucht.

Zum Start waren `main` und `origin/main` bei `d10cb4d65ee58015210a93f3441bd06f31289075` identisch. `git ls-remote --heads origin` zeigte nur `main`. Der Arbeitsbaum war sauber. Artur genehmigte für diese Organisation einmalig die direkte Veröffentlichung auf `main` und anschließend den Branch `feature/versicherungsspiegel`.

Die [Zusammenarbeit](../../ZUSAMMENARBEIT.md) trennt vorhandene APIs von Vorschlägen. Beispiel für die Präsentation ist `data.rows.length` in `frontend/src/App.jsx`. Eine neue Kennzahl muss dieselben Sichtbarkeitsregeln wie die Liste anwenden. Vor 009 sind insbesondere Aufgabenrechte beim Beraterwechsel zu klären. Die getrennten Berichte vermeiden konkurrierende Änderungen im Sammelbericht.

AGENTS.md, ROADMAP.md, CHANGELOG.md, ENTWICKLUNGSBERICHT.md und PROJEKTTAGEBUCH.md wurden ergänzt. Neu sind ZUSAMMENARBEIT.md, dieser Bericht und die [Vorlage](../VORLAGE.md). Keine Migration oder funktionale Änderung.

Codex prüfte den Ausgangsstand mit pytest (43/43), den Frontend-Tests (18/18), Oxlint und dem Vite-Build mit `--emptyOutDir=false`. Alle erfolgreich. Kein neuer Browser-, Docker- oder Azure-Test. Marius’ persönliche Abnahmen bleiben offen. Nächste Schritte sind die fachlichen Absprachen zu 008.1 und 009.
