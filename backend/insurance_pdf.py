"""Nur freigegebene Vergleichsfelder, nie Vertragsverwaltung oder private Notizen."""
from datetime import date
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, KeepTogether

INK, SEA, PALE = "#102E47", "#006E70", "#EAF6F5"


def eur(value):
    return value.replace(".", ",") + " EUR" if value is not None else "unvollständig"


def p(text, size=10, color=INK, bold=False, keep=False):
    style = ParagraphStyle("sea", fontName="Helvetica-Bold" if bold else "Helvetica",
                           leading=size*1.35, fontSize=size, textColor=HexColor(color),
                           keepWithNext=keep, spaceAfter=4)
    return Paragraph(escape(str(text)).replace("\n", "<br/>"), style)


def grid(rows, widths):
    table = Table([[p(x, 9, "#FFFFFF" if not i else INK, not i) for x in row]
                   for i, row in enumerate(rows)], colWidths=widths, repeatRows=1, splitInRow=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), HexColor(SEA)),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [HexColor(PALE), HexColor("#F4F7FA")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 6)]))
    return table


def render(view):
    output = BytesIO()
    plan = "name" in view
    title = "Konzeptvergleich" if plan else "Versicherungsspiegel"
    doc = SimpleDocTemplate(output, pagesize=A4, leftMargin=42, rightMargin=42,
                            topMargin=88, bottomMargin=66, title=title, author="Finansea")

    def frame(canvas, document):
        canvas.setFillColor(HexColor(INK))
        canvas.rect(0, 777, 596, 65, stroke=0, fill=1)
        canvas.setFillColor(HexColor("#95E6D7"))
        canvas.setFont("Helvetica-Bold", 18)
        canvas.drawString(48, 801, "Finansea")
        canvas.setFont("Helvetica", 10)
        canvas.drawRightString(547, 803, f"{title}   /   {date.today():%d.%m.%Y}")
        canvas.setFillColor(HexColor(INK))
        canvas.drawString(48, 35, "Orientierungshilfe   /   Keine vollständige Beratungsdokumentation")
        canvas.drawRightString(547, 35, f"Seite {document.page}")

    story = [p(view.get("name", title), 21, INK, True),
             p(f"{view['customer']}   |   Beratung: {view['advisor']}   |   Stand: {view['created'][:10]}")]
    if plan:
        status = "Abgeschlossen" if view["closed"] else "Entwurf"
        story.extend([p(f"Vorschlag · {status} · Bearbeitung: {view['editor']}", 11, SEA, True),
                      p("Das Szenario umfasst alle Vorschläge unabhängig von Entscheidungen. Keine Vertragsumstellung.")])
    story.append(Spacer(1, 8))
    month = view["monthly"]
    if plan:
        story.append(grid([["Beitrag", "Bisher", "Vorschlag", "Differenz"],
                           ["Monat", *map(eur, month)],
                           ["Jahr", *map(eur, [view["before"], view["after"], view["delta"]])]], [94, 135, 135, 134]))
        diff = view["delta"]
        label = "Ersparnis" if diff and diff.startswith("-") else "Mehrkosten"
        result = "Berechnung unvollständig" if not diff else f"{label} pro Jahr: {eur(diff.lstrip('-'))}"
        story.extend([Spacer(1, 6), p(result, 12, SEA, True),
                      p("Einmalige Kosten separat: " + (eur(view["cost"]) if view["cost"] else "keine Angabe"))])
    else:
        story.append(p(f"Monat: {eur(month[0])}    /    Jahr: {eur(view['before'])}", 14, SEA, True))
    story.append(p("Zahlbetrag × 12, 4, 2 oder 1 pro Jahr. Monat = Jahr / 12. Rundung auf Cent erst beim Ergebnis. "
                   "Aktiv und gekündigt zählen bis zur Statusänderung. Beantragt, beitragsfrei und beendet zählen nicht. "
                   "Unbekannt bedeutet fehlende Information.", 9))
    for i, row in enumerate(view["rows"], 1):
        begin = len(story)
        c, a = row["current"], row["proposal"]
        story.extend([Spacer(1, 12), p(f"{i:02}   {row['sector']}", 14, SEA, True, True)])
        if c:
            label = " · ".join(filter(None, [c["company"], c["tariff"], c["status"]]))
            story.append(p(f"IST   {label} · {eur(row['before'])} jährlich", bold=True))
            story.append(p(f"Zahlbetrag: {eur(c['premium'] or None)} · {c['frequency']} · Beginn: {c['start'] or 'offen'}", 9))
            story.append(p("Prüfung: " + c["review"] + "   |   Quelle: " + (c["source"] or "offen"), 9))
        if a:
            product = " ".join(filter(None, [a["company"], a["tariff"]]))
            label = " · ".join(filter(None, [a["action"], product]))
            story.append(p(f"SOLL   {label} · {eur(row['after'])} jährlich", bold=True))
            story.append(p(f"Entscheidung: {a['decision']}   |   Annahme durch Versicherer: {a['acceptance']}"))
            story.append(p(f"Umsetzung: {a.get('implemented') or 'nicht bestätigt'}   |   Differenz pro Jahr: {eur(row['delta'])}"))
            for k, label in [("start","Beginn"), ("reason","Begründung"), ("advantages","Vorteile"),
                             ("risks","Nachteile und Risiken"), ("conditions","Voraussetzungen"), ("source","Quelle")]:
                if a[k]:
                    story.append(p(label + ": " + a[k]))
        if row["differences"]:
            if a and a["action"] in ("Neu abschließen", "Wechseln", "Anpassen"):
                story.append(grid([["Leistung", "Bisher", "Vorschlag", "Bewertung"]] +
                                  [[d["label"], d["old"], d["new"], d["rating"]] for d in row["differences"]],
                                  [141, 111, 111, 135]))
            else:
                story.append(grid([["Leistung", "Bisher"]] +
                                  [[d["label"], d["old"]] for d in row["differences"]], [200, 298]))
        story[begin:] = [KeepTogether(story[begin:])]
    if plan:
        story.extend([Spacer(1, 12), p("Nächste Schritte", 13, SEA, True, True),
                      p(view["next"] or "Gemeinsam klären")])
    doc.build(story, onFirstPage=frame, onLaterPages=frame)
    return output.getvalue()
