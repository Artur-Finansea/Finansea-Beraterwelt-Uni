"""Vektorbericht aus der freigegebenen Kundensicht, ohne eigene Finanzlogik."""
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (Flowable, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate,
                               Spacer, Table, TableStyle)

from .report import eur, period

INK, SEA, FAINT, WHITE = "#102E47", "#086C72", "#E8F5F3", "#FFFFFF"
WIDTH = 500


def text(value, size=10, color=INK, bold=False, keep=False):
    style = ParagraphStyle("sea", fontName="Helvetica-Bold" if bold else "Helvetica",
                           leading=size * 1.32, fontSize=size, textColor=HexColor(color),
                           keepWithNext=keep, spaceAfter=5, splitLongWords=True)
    return Paragraph(escape(str(value)), style)


def grid(headers, rows, widths, compact=False):
    pad = 3 if compact else 5
    data = [[text(cell, 9, INK if i else WHITE, not i or not j)
             for j, cell in enumerate(row)] for i, row in enumerate([headers, *rows])]
    t = Table(data, colWidths=widths, repeatRows=1, splitInRow=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), HexColor(INK)),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [HexColor(FAINT), HexColor("#F6F9FC")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), pad),
        ("BOTTOMPADDING", (0, 0), (-1, -1), pad)]))
    return t


def matrix(products, rows, compact=False):
    count = len(products)
    return grid(["Kennzahl"] + [p["code"] for p in products], rows,
                [125] + [375/count] * count, compact=compact)


class Curve(Flowable):
    width, height = WIDTH, 202

    def __init__(self, products):
        super().__init__()
        self.products = products
        self.width, self.height = WIDTH, 246

    def draw(self):
        c = self.canv
        end = max(p["months"] for p in self.products)
        points = [[dict(month=0, closing=p["opening"], paid="0", without=p["opening"]), *p["years"]] for p in self.products]
        peak = max(float(r[k]) for line in points for r in line for k in ("closing", "paid", "without")) or 1
        c.setFont("Helvetica", 9)
        for i in range(5):
            y = 26 + 51*i
            c.setStrokeColor(HexColor("#D2E3E9"))
            c.line(88, y, 480, y)
            tick = peak*i/4
            unit = " €"
            for factor, suffix in [(1e12, " Bio. €"), (1e9, " Mrd. €"), (1e6, " Mio. €")]:
                if tick >= factor:
                    tick, unit = tick/factor, suffix
                    break
            number = format(tick, ",.2f" if tick < 1e5 else ".3g").replace(",", " ").replace(".", ",")
            c.drawRightString(83, y-3, number + unit)
        for m in sorted({0, end//4, end//2, 3*end//4, end}):
            x = 88+392*m/end
            c.drawCentredString(x, 8, period(m) or "Start")
        for v, line in zip(self.products, points):
            c.setStrokeColor(HexColor(v["color"]))
            for key, dash, width in [("without", [5, 3], 1), ("closing", v["dash"], 2), ("paid", [1, 3], 1)]:
                c.setStrokeColor(HexColor("#AF5A10" if key == "without" else v["color"]))
                c.setDash(dash)
                c.setLineWidth(width)
                coords = [(88+392*r["month"]/end, 26+204*float(r[key])/peak) for r in line]
                for a, b in zip(coords, coords[1:]):
                    c.line(*a, *b)
                c.setDash()
                c.circle(*coords[-1], 2.5)


class Bars(Flowable):
    def __init__(self, products, series, grouped=False):
        super().__init__()
        self.products, self.series = products, series
        self.grouped = grouped
        self.step = 12*len(series)+5 if grouped else 24
        self.width, self.height = WIDTH, len(products)*self.step+8

    def draw(self):
        c = self.canv
        peak = max(sum(abs(float(r[i+1] or 0)) for r in self.series)
                   for i in range(len(self.products))) or 1
        if self.grouped:
            peak = max(abs(float(value or 0)) for row in self.series for value in row[1:]) or 1
        for i, v in enumerate(self.products):
            y = self.height-21-self.step*i
            c.setFillColor(HexColor(v["color"]))
            c.setFont("Helvetica-Bold", 11)
            c.drawString(2, y+4, v["code"])
            left = 25
            for j, r in enumerate(self.series):
                width = 463 * abs(float(r[i+1] or 0))/peak
                if self.grouped:
                    c.setFillColor(HexColor(v["color"]))
                    c.setFillAlpha(1-j*0.26)
                    c.rect(25, y-12*j, width, 10, fill=1, stroke=0)
                    c.setFillAlpha(1)
                    continue
                if width:
                    c.setFillColor(HexColor(v["color"]) if not j else HexColor(
                        ["#4983AB", "#79909E", "#A74D18", "#813F87", "#487127", "#AA665D", "#626894"][j-1]))
                    c.rect(left, y, width, 15, fill=1, stroke=0)
                    left += width


def render(view):
    out = BytesIO()
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=41, rightMargin=41, topMargin=73,
                            bottomMargin=57, title="Finansea | Altersvorsorgevergleich", author="Finansea")
    products = view["products"]
    story = []

    def frame(c, doc):
        c.saveState()
        c.setFillColor(HexColor(INK))
        c.rect(0, 789, A4[0], 53, stroke=0, fill=1)
        c.setFillColor(HexColor(WHITE))
        c.setFont("Helvetica-Bold", 17)
        c.drawString(48, 810, "finansea")
        c.setFont("Helvetica", 10)
        c.drawRightString(547, 810, "ALTERSVORSORGE    /    " + view["stamp"])
        c.setFillColor(HexColor(SEA))
        c.setFont("Helvetica", 9)
        c.drawString(48, 30, "Illustrative Modellrechnung vor Steuern   ·   Keine Garantie oder Empfehlung")
        c.drawRightString(547, 30, f"Seite {doc.page}")
        c.restoreState()

    def title(label, heading):
        story.extend([text(label, 10, SEA, True, True), text(heading, 21, INK, True, True)])

    def add_section(n):
        block = view["sections"][n]
        title(f"0{n+1}   /   VERGLEICH", block["title"])
        story.append(text(block["text"], 11))
        story.append(Spacer(1, 7))
        if n == 1:
            story.append(Curve(products))
            story.append(text("Orange gestrichelt · Ohne interne Kosten ab Beginn. Identische Linien liegen übereinander.", 9))
            for p in products:
                story.append(text(p["code"]+"   "+p["name"]+"   /   "+p["term"], 10, p["color"], True))
            story.append(matrix(products, [[label] + [eur(p[k]) for p in products]
                                           for label, k in [("Beiträge", "paid"), ("Endkapital", "closing")]]))
        else:
            series = [r for r in block["bars"] if any(float(x or 0) for x in r[1:])] if n == 0 else block["bars"]
            if (n in (3, 5) or (n == 0 and len(products) <= 3)) and any(float(x or 0) for r in series for x in r[1:]):
                story.append(Bars(products, series, grouped=n==5))
                order = "Von oben nach unten" if n == 5 else "Von links nach rechts"
                story.append(text(order + " · " + " / ".join(r[0] for r in series), 9))
            if n == 2:
                story.append(text("Interne Abzüge + Effekt der Wertentwicklung = Kapitaldifferenz", 12, SEA, True, True))
                for p in products:
                    e = p["effect"]
                    if float(e["removed"]):
                        story.append(text(f"{p['code']}    {eur(e['removed'])}  +  ({eur(e['compound'])})  =  {eur(e['impact'])}",
                                          14, p["color"], True, True))
                story.append(matrix(products, block["rows"]))
                if block["parts"]:
                    story.append(Spacer(1, 10))
                    story.append(text("Direkte Kosten im Detail", 12, SEA, True, True))
                    story.append(matrix(products, block["parts"]))
            elif n == 0:
                rows = [view["assumptions"][4], view["assumptions"][2], *block["rows"],
                        ["Direkte Kosten"] + [eur(p["costs"]) for p in products]]
                story.append(matrix(products, rows, compact=len(products)>3))
            else:
                story.append(matrix(products, block["rows"], compact=n in (3, 4, 5)))


    selected = ", ".join(v["code"] for v in products)
    title("FINANSEA   /   "+view["state"], "Deine Altersvorsorge im Vergleich")
    story.append(text(f"Auswahl {selected} von {view['total']} Varianten   ·   A als Referenz   ·   Modell {view['model']}"))
    if view["example"]:
        story.append(text("Fiktives Rechenbeispiel", 10, SEA))
    for p in products:
        story.append(text(p["code"]+"    "+p["name"]+"    /    "+p["term"], 11, p["color"], True))
    story.append(Spacer(1, 10))
    add_section(0)
    if view["notices"]:
        story.append(text("Bewusst bestätigte Unterschiede", 12, SEA, True, True))
        for p in products[1:]:
            notes = [n["effect"] for n in view["notices"] if products[n["index"]] == p]
            if notes:
                story.append(text(p["code"]+"   ·   "+" / ".join(notes)))
    for n in range(1, len(view["sections"])):
        if n == 4:
            start = len(story)
            story.append(Spacer(1, 14))
            add_section(n)
            story[start:] = [KeepTogether(story[start:])]
        else:
            story.append(PageBreak())
            add_section(n)
    story.append(PageBreak())
    title("GRUNDLAGEN", "Annahmen und Grenzen")
    story.append(matrix(products, view["assumptions"]))
    story.extend([Spacer(1, 14), text("Die Marktrendite ist eine Annahme und kann sich ändern. "
                  "Keine Berechnung von Steuern, Renten oder Garantien. Startkapital ist kein neuer Beitrag. "
                  "Externe Zahlungen sind im Aufwand enthalten. Restablösung separat beachten. "
                  "Bei Teilkosten ist die Gesamtsumme offen. Einzelwerte werden auf Cent gerundet.")])
    if view["sections"][2]["zero"]:
        story.append(text("Weitere Kostenpositionen mit 0 € in allen Varianten", 11, SEA, True, True))
        story.append(text(" · ".join(r[0] for r in view["sections"][2]["zero"])))
    for p in products:
        if p["gap"]:
            story.append(text(p["code"]+"   ·   "+p["gap"]))
    story.append(PageBreak())
    title("ANHANG", "Jahreswerte je Vertrag")
    for p in products:
        if p != products[0] and len(p["years"]) >= 20:
            story.append(PageBreak())
        rows = [[period(r["month"])] + [eur(r[k]) for k in ("paid", "closing", "internal", "external")]
                for r in p["years"]]
        header = [p["code"]+" · Stand", "Beiträge gesamt", "Kapital", "Intern im Jahr", "Extern im Jahr"]
        story.extend([text(p["code"]+"    "+p["name"], 11, p["color"], True, True),
                      grid(header, rows, [74, 113, 113, 100, 100], compact=True)])
    doc.build(story, onFirstPage=frame, onLaterPages=frame)
    return out.getvalue()
