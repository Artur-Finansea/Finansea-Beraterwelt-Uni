"""Statische A4-Ausgabe aus dem gespeicherten Stand, ohne Formularfelder."""
from datetime import date
from decimal import Decimal
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

import reportlab
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Table, TableStyle, KeepTogether,
                               Spacer, CondPageBreak)

if __package__:
    from .document_form import HINTS
else:
    from document_form import HINTS

for font, filename in [("Doc", "Vera.ttf"), ("DocBold", "VeraBd.ttf")]:
    pdfmetrics.registerFont(TTFont(font, str(Path(reportlab.__file__).parent / "fonts" / filename)))

NAVY, SEA, MUTED, LINE, PALE = map(HexColor, ["#102E47", "#006D70", "#485F70", "#CADBDC", "#EAF6F4"])
WIDTH = 500


def euro(value):
    return f"{Decimal(value.replace(',', '.')):,.2f}".translate(str.maketrans(",.", ".,")) + " €"


def paragraph(value, size=10.4, bold=False, color=NAVY, keep=False):
    style = ParagraphStyle("doc", fontName="DocBold" if bold else "Doc", fontSize=size,
                           leading=size*1.42, textColor=color, keepWithNext=keep,
                           splitLongWords=True, spaceAfter=3)
    return Paragraph(escape(str(value)).replace("\n", "<br/>"), style)


def grid(labels, rows, widths):
    header = [paragraph(t, 8.2, True, SEA) for t in labels]
    body = [[paragraph(v, 9) for v in row] for row in rows]
    table = Table([header, *body], colWidths=widths, repeatRows=1, splitInRow=1)
    table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"), ("BACKGROUND", (0, 0), (-1, 0), PALE),
        ("LINEBELOW", (0, 1), (-1, -1), .45, LINE),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    return table


def signatures(f, stamp):
    names = [(f["customer"], "Kunde / Kundin"), (f["advisor"], "Berater / Beraterin")]
    names.extend((p["name"], p["role"]) for p in f["people"] if p["sign"])
    blocks = [Spacer(1, 7), paragraph(stamp, 8.5, color=MUTED), Spacer(1, 6),
              paragraph("Unterschriften", 13, True, SEA, True)]
    for i in range(0, len(names), 2):
        cells = []
        for name, role in names[i:i+2]:
            cells.append([paragraph(name or "Name fehlt", 9.5, True), paragraph(role, 8.5, color=MUTED),
                          Spacer(1, 100 if f["products"] else 88), paragraph("Ort, Datum und Unterschrift", 8.3, color=MUTED)])
        table = Table([cells], colWidths=[250]*len(cells), hAlign="LEFT")
        table.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                                   ("LINEBELOW", (0, 0), (-1, -1), .6, LINE)]))
        blocks.append(table)
    return KeepTogether(blocks)


def render(doc, when):
    output = BytesIO()
    pdf = SimpleDocTemplate(output, pagesize=A4, topMargin=86, bottomMargin=52,
                            leftMargin=41, rightMargin=41, title="Finansea | Beratungsdokumentation",
                            author="Finansea · Uni-Projekt")
    f = doc.payload["form"]

    def frame(c, _):
        c.saveState()
        c.setFillColor(NAVY)
        c.rect(0, 769, A4[0], 73, fill=1, stroke=0)
        c.setFont("DocBold", 11)
        c.setFillColor(HexColor("#95E7D7"))
        c.drawString(48, 815, "finansea")
        c.setFont("DocBold", 17)
        c.setFillColor(HexColor("#FFFFFF"))
        c.drawString(48, 787, "Beratungsdokumentation")
        c.setFont("DocBold", 9)
        c.drawRightString(547, 815, "ENDFASSUNG" if when else "ENTWURF  /  VORSCHAU")
        c.setFont("Doc", 9)
        c.drawRightString(547, 789, f"{doc.number}   /   Version {doc.version}")
        c.setFillColor(MUTED)
        c.setStrokeColor(LINE)
        c.line(48, 44, 547, 44)
        c.setFont("Doc", 8)
        c.drawString(48, 27, "Finansea   /   Uni-Projekt    ·    Fiktive Angaben")
        c.drawRightString(547, 27, f"Seite {c.getPageNumber()}")
        c.restoreState()

    story = []

    def section(title):
        story.extend([Spacer(1, 14 if f["products"] else 6), paragraph(title, 13, True, SEA, True)])

    def field(title, value):
        if value:
            story.extend([Spacer(1, 4), paragraph(title, 9.2, True, MUTED, True), paragraph(value)])

    def join(*parts):
        return "  ·  ".join(s for s in parts if s) or "–"

    day = date.fromisoformat(f["day"]).strftime("%d.%m.%Y") if f["day"] else ""
    story.append(grid(["Gespräch", "Datum und Zeit", "Ort oder Kanal"],
                      [[f["type"], join(day, " – ".join(t for t in [f["start"], f["end"]] if t)), f["place"]]],
                      [135, 205, 160]))
    section("Beteiligte")
    persons = [["Kunde / Kundin", f["customer"], join(f["address"], f["customerEmail"])],
               ["Beratung", f["advisor"], join(f["company"], f["status"], f["advisorEmail"])]]
    persons += [[p["role"], p["name"], ""] for p in f["people"]]
    story.append(grid(["Rolle", "Name", "Weitere Angaben"], persons, [110, 150, 240]))
    section("Anlass und Kundenwunsch")
    field("Initiative", f["initiator"])
    story.append(paragraph("\n".join(dict.fromkeys(x for x in [f["topic"], f["wish"], f["goals"]] if x))))
    section("Bestehende Absicherung")
    if doc.payload["contracts"]:
        story.append(grid(["Sparte", "Gesellschaft", "Kurzleistung"],
                          [[c["sector"], c["company"], c["service"]] for c in doc.payload["contracts"]],
                          [112, 145, 243]))
    else:
        story.append(paragraph(f["stock"] or "Angabe fehlt"))
    section("Bedarf und Prioritäten")
    story.append(paragraph(f["needs"]))
    field("Prioritäten", f["priority"])
    field("Anlageziel", f["investment"])
    field("Zeithorizont", f["horizon"])
    if doc.payload["comparisons"]:
        section("Vergleichswerte vor Steuern")
        story.append(grid(["Quelle", "Variante", "Eingezahlt", "Endkapital"],
                          [[c[k] for k in ("reference", "name", "paid", "closing")]
                           for c in doc.payload["comparisons"]], [120, 140, 115, 125]))
    if f["recommendation"] == "Ohne konkrete Empfehlung":
        section("Gespräch ohne konkrete Empfehlung")
        story.append(paragraph(f["noReason"]))
        field("Nächste Schritte", f["next"])
    for i, p in enumerate(f["products"], 1):
        # Bei wenig Restplatz die Entscheidung mit dem zugehörigen Produkt beginnen.
        story.append(CondPageBreak(390 if i == len(f["products"]) else 200))
        section(f"Empfehlung {i}" if len(f["products"]) > 1 else "Besprochene Empfehlung")
        try:
            premium = euro(p["premium"])
        except ArithmeticError:
            premium = "Angabe prüfen"
        story.append(grid(["Gesellschaft", "Tarif", "Beitrag"],
                          [[p["company"], p["tariff"], join(premium, p["period"])]], [160, 165, 175]))
        field("Angebots- oder Vertragsnummer", p["number"])
        field("Leistung", p["benefit"])
        field("Besprochene Alternativen", p["alternatives"])
        field("Individuelle Begründung", p["reason"])
        decision = paragraph("Kundenentscheidung   /   " + (p["decision"] or "Angabe fehlt"), 10.5, True, SEA)
        badge = Table([[decision]], colWidths=[WIDTH])
        badge.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), PALE),
                                   ("LINEBEFORE", (0, 0), (0, 0), 3, SEA),
                                   ("TOPPADDING", (0, 0), (0, 0), 8),
                                   ("BOTTOMPADDING", (0, 0), (0, 0), 8)]))
        story.extend([Spacer(1, 6), badge])
        field("Abweichende Entscheidung", p["deviation"])
        field("Gründe der Kundenseite", p["grounds"])
        field("Nächste Schritte", p["next"])
    if f["given"]:
        story.append(CondPageBreak(535 if any(p["sign"] for p in f["people"]) else 290))
        section("Besprochene Hinweise")
        for key, label in HINTS.items():
            if key in f["given"]:
                field(label, f[key])
    stamp = when.strftime("%d.%m.%Y um %H:%M UTC") if when else "Entwurf"
    story.append(signatures(f, f"Erstellt von {doc.author}  ·  {stamp}"))
    pdf.build(story, onFirstPage=frame, onLaterPages=frame)
    return output.getvalue()
