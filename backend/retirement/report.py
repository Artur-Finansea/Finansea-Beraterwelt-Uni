"""Freigegebene Sicht auf Vergleichswerte. Rechenlogik bleibt im Vorsorgekern."""
from datetime import date
from decimal import Decimal as D

from . import web
from .simulation import simulate
from .whatif import cost_effect

COLORS = ["#086C72", "#3555AD", "#A74D18", "#813F87", "#487127"]
DASHES = [[], [10, 4], [3, 3], [12, 4, 3, 4], [6, 3]]
COSTS = [
    ("Abschluss", ["alpha"]), ("Verwaltung", ["beta", "gamma", "piece", "entry", "extraCost"]),
    ("Fonds", ["fund"]), ("Transaktionen", ["trade"]), ("Sonstige", ["load", "transfer"]),
    ("Internes Honorar", []), ("Externes Honorar / Tilgung", ["principal"]),
    ("Finanzierung", ["interest", "fees"])
]
QUESTIONS = [
    "Was zahlst du ein?", "Wie entwickelt sich das Guthaben?", "Welche Kosten fallen an?",
    "Was bleibt am Ende?", "Was entspricht das in heutiger Kaufkraft?",
    "Was ändert sich bei anderer Marktentwicklung?"
]


def fmt(value):
    number = D(value.replace(",", "."))
    return format(number, ",f").replace(",", "_").replace(".", ",").replace("_", ".").removesuffix(",00")


def eur(value):
    return fmt(value) + " €" if value is not None else "offen"


def period(months):
    years, rest = divmod(months, 12)
    return " ".join(filter(None, [f"{years} J." if years else "", f"{rest} Mon." if rest else ""]))


def delta(a, b):
    return web.money(D(a) - D(b)) if a is not None and b is not None else None


def local_date(value):
    return date.fromisoformat(value).strftime("%d.%m.%Y")


def variant(index, p, result, detail, start):
    effect, comparison_years = cost_effect(p, result)
    months = int(p["months"])
    total = D(0)
    years = []
    for i, row in enumerate(detail["years"], 1):
        total += D(row["paid"])
        years.append(dict(month=min(i * 12, months), paid=web.money(total), closing=row["closing"],
                          internal=row["internal"], external=row["external"],
                          without=web.money(comparison_years[i-1].closing)))
    breakdown = detail["breakdown"]
    costs = []
    for i, (_, keys) in enumerate(COSTS):
        if i == (6 if p["location"] == "external" else 5):
            keys = keys + ["fee", "service"]
        costs.append(web.money(sum((D(breakdown.get(k, "0")) for k in keys), D(0))))
    existing = p["mode"] == "Bestand"
    cause = []
    if p["basis"] == "net":
        costs[2] = None
        cause.append("Fondskosten in der Rendite enthalten und nicht isolierbar. Die Gegenrechnung entfernt nur bezifferte interne Abzüge")
    if result["settlement"] is None or D(result["settlement"]):
        cause.append("Restablösung separat zu prüfen")
    if existing and D(p["initial"].replace(",", ".")) != D(p["transfer"].replace(",", ".")):
        cause.append("Der Transferabzug am Stichtag zählt zu den internen Kosten")
    interval = {"1": "monatlich", "3": "vierteljährlich", "6": "halbjährlich", "12": "jährlich"}
    return dict(**result, code="ABCDE"[index], color=COLORS[index], dash=DASHES[index],
                name=p["name"], months=months, term=period(months), years=years, parts=costs,
                gap=" · ".join(cause), start=local_date(p["asof"] if existing else start), effect=effect,
                market=fmt(p["market"]) + " %", inflation=fmt(p["inflation"]) + " %",
                basis="nach Fondskosten" if p["basis"] == "net" else "vor Fondskosten",
                rate="Laut Bestandsplan · " + interval[p["interval"]] if existing else (
                    ("anfangs " if D(p["dynamic"].replace(",", ".")) else "") +
                    eur(p["rate"]) + " " + interval[p["interval"]]),
                timing="Periodenbeginn" if p["timing"] == "early" else "Periodenende",
                duration=period(int(p["duration"])) or "0 Mon.", mode=p["mode"],
                dynamic="laut Plan" if existing else fmt(p["dynamic"]) + " %",
                lump=eur(p["lump"]), extras=eur(str(sum((D(x.split(":")[1].strip().replace(",", "."))
                    for x in p["extras"].split(";") if ":" in x), D(0)))))


def monthly_gap(a, b):
    # Gleiche durchgängige Monatspläne ohne Dynamik, Einmal- oder Sonderbeträge.
    for p in (a, b):
        if (p["mode"] != "Neu" or p["interval"] != "1" or int(p["months"]) != int(p["duration"])
                or p["extras"] != "0" or D(p["dynamic"].replace(",", ".")) or D(p["lump"].replace(",", "."))):
            return None
    if a["timing"] != b["timing"]:
        return None
    return D(b["rate"].replace(",", ".")) - D(a["rate"].replace(",", "."))


def explanation(v, ref, a, b):
    code = v["code"]
    if not v["comparable"]:
        return f"{code} und A haben unterschiedliche Zeiträume. Endwerte separat lesen."
    paid, end = D(v["paidDiff"]), D(v["endDiff"])
    prefix = f"{code} gegenüber A"
    monthly = monthly_gap(a, b)
    if paid:
        direction = "mehr" if paid > 0 else "weniger"
        if monthly and monthly * v["months"] == paid:
            count, rest = divmod(v["months"], 12)
            span = v["term"] if rest else ("einem Jahr" if count == 1 else f"{count} Jahren")
            text = (f"Du zahlst in {code} jeden Monat {eur(str(abs(monthly)))} {direction} ein als in A. "
                    f"Nach {span} sind das {eur(str(abs(paid)))} {direction}.")
        else:
            text = f"{prefix} · Insgesamt {eur(str(abs(paid)))} {direction} eingezahlt."
    else:
        text = f"{prefix} · Gleiche Einzahlungen."
    if paid == end and all(v[k] == ref[k] for k in ("opening", "growth", "internal")):
        if paid:
            text += " Der gesamte Kapitalunterschied kommt aus den Beiträgen."
        if all(p["gain"] is not None and not D(p["gain"]) for p in (v, ref)):
            text += " Der Ertrag liegt bei beiden Verträgen bei 0 €."
    else:
        text += (" Das Endkapital ist gleich." if not end else
                 " Abstand im Endkapital: " + eur(str(abs(end))) + ".")
    if any(p[k] is None or D(p[k]) for p in (v, ref) for k in ("opening", "external", "settlement")):
        text += " Beim Ertrag sind Startkapital, externe Zahlungen und Restablösung berücksichtigt."
    return text


def cost_section(items):
    def row(label, key):
        return [label] + [eur(v[key]) for v in items]

    parts, zero = [], []
    for i, (label, _) in enumerate(COSTS):
        values = [v["parts"][i] for v in items]
        target = zero if all(x is not None and not D(x) for x in values) else parts
        target.append([label] + [eur(x) if x is not None else "enthalten · Betrag offen" for x in values])
    known_zero = all(p["costs"] is not None and not D(p["costs"]) for p in items)
    if known_zero:
        group = "beiden Verträgen" if len(items) == 2 else "allen Varianten"
        message = f"Bei {group} fallen im Modell 0 € direkte Kosten an."
    else:
        message = "Wir vergleichen jeden Vertrag mit sich selbst, einmal mit und einmal ohne interne Abzüge."
        if any(D(p["effect"]["compound"]) < 0 for p in items):
            message += " Ein negativer Anteil bedeutet, dass auch das abgezogene Geld an Wert verloren hätte."
        elif any(D(p["effect"]["compound"]) > 0 for p in items):
            message += " Das abgezogene Geld kann nicht mehr mitwachsen. Dieser entgangene Ertrag ist keine weitere Gebühr."
        if any(D(p["external"]) or D(p["settlement"] or "0") for p in items):
            message += " Externe Zahlungen und Finanzierung zählen zum Kundenaufwand, nicht zur Kapitaldifferenz."
        for p in items:
            if p["gap"]:
                message += f" {p['code']} · {p['gap']}."
    rows = [row("Direkte Kosten gesamt", "costs"), row("Davon extern bezahlt", "external"),
            row("Restablösung", "settlement")]
    for label, key in [("Interne Abzüge", "removed"), ("Effekt der Wertentwicklung", "compound"),
                       ("Kapitaldifferenz", "impact"), ("Ohne interne Abzüge", "without")]:
        rows.append([label] + [eur(v["effect"][key]) for v in items])
    rows.append(row("Endkapital vor Steuern", "closing"))
    return dict(title=QUESTIONS[2], text=message, rows=rows, parts=parts, zero=zero,
                knownZero=known_zero, bars=[])


def report(payload, selection, rates, revision=None, stamp=None, historical=False):
    products = payload["products"]
    if selection is None:
        selection = list(range(len(products)))
    if (not isinstance(selection, list) or not 2 <= len(selection) <= len(products)
            or any(type(i) is not int or not 0 <= i < len(products) for i in selection)
            or selection != sorted(set(selection)) or selection[0] != 0):
        raise ValueError
    if not isinstance(rates, list) or len(rates) > 2:
        raise ValueError
    start = stamp or date.today().isoformat()
    items = [variant(i, products[i], payload["results"][i], payload["details"][i], start)
             for i in selection]
    ref = items[0]
    for v in items:
        same = (v["months"], v["start"]) == (ref["months"], ref["start"])
        v["comparable"] = same
        for key, name in [("closing", "endDiff"), ("paid", "paidDiff"), ("gain", "gainDiff")]:
            v[name] = delta(v[key], ref[key]) if same else None
        v["points"] = (str(D(v["annual"]) - D(ref["annual"]))
                       if same and v["annual"] is not None and ref["annual"] is not None else None)
    notes = [explanation(v, ref, products[0], products[i]) for i, v in zip(selection[1:], items[1:])]
    identical = []
    for j, v in enumerate(items):
        for other in items[:j]:
            if (v["start"] == other["start"] and v["opening"] == other["opening"]
                    and [(x["month"], x["closing"]) for x in v["years"]]
                    == [(x["month"], x["closing"]) for x in other["years"]]):
                identical.append(v["code"] + " und " + other["code"])
                break
    warnings = [dict(index=selection.index(n["index"]), field=n["field"], effect=n["effect"], delta=n["delta"])
                for n in payload["notices"] if n["index"] in selection]
    scenarios = []
    for rate in rates:
        if not isinstance(rate, str) or len(rate) > 36:
            raise ValueError
        results = []
        for i in selection:
            changed = dict(products[i], market=rate)
            summary = web.summary(simulate(web.scenario(changed)))
            summary["effect"], _ = cost_effect(changed, summary)
            results.append(summary)
        for j, row in enumerate(results):
            row["endDiff"] = delta(row["closing"], results[0]["closing"]) if items[j]["comparable"] else None
        scenarios.append(dict(rate=fmt(rate)+" %", results=results))

    sections = []

    def section(text, rows, bars):
        sections.append(dict(title=QUESTIONS[len(sections)], text=text, rows=rows, bars=bars))

    def row(title, key, formatter=eur):
        return [title] + [formatter(v[key]) for v in items]

    def bar(label, key):
        return [label] + [v[key] for v in items]

    section(" ".join(notes), [
        row("Eingezahlt", "paid"), row("Startkapital", "opening"), row("Extern bezahlt", "external"),
        row("Kundenaufwand", "expense"), row("Ertrag nach Kosten", "gain"), row("Endkapital", "closing")
    ], [bar("Beiträge", "paid"), bar("Extern", "external")])
    line_note = ("Kapitalverläufe decken sich: " + ", ".join(identical) + ". " if identical else "")
    if not all(v["comparable"] for v in items):
        line_note += "Unterschiedliche Zeiträume. Jede Linie endet am eigenen Ablauf. "
    section(line_note + "Die feine gepunktete Linie zeigt die bis dahin eingezahlten Beiträge je Vertrag.", [], [])
    sections.append(cost_section(items))

    def difference(label, key, unit=" €"):
        return [label] + ["Referenz"] + [
            ("anderer Zeitraum" if not v["comparable"] else
             fmt(v[key])+unit if v[key] is not None else "nicht bestimmbar") for v in items[1:]]
    section(" ".join(notes) + " Endkapital vor Steuern.", [
        row("Endkapital", "closing"), difference("Abstand zu A", "endDiff"),
        row("Startkapital", "opening"), row("Kundenaufwand", "expense"), row("Restablösung", "settlement"),
        row("Ertrag nach Kosten", "gain"), difference("Ertragsabstand", "gainDiff"),
        row("Kundenrendite p. a.", "annual", lambda x: fmt(x)+" %" if x is not None else "Zahlungsreihe nicht eindeutig"),
        difference("Renditeabstand", "points", " %-Punkte")
    ], [bar("Endkapital", "closing")])
    section("Zwei Sichtweisen auf denselben Betrag. Die Kaufkraft bezieht sich auf den jeweiligen Starttag.", [
        row("Bezugszeitpunkt", "start", str), row("Inflation p. a.", "inflation", str),
        row("Nominal", "closing"), row("Kaufkraft", "real")
    ], [bar("Nominal", "closing"), bar("Kaufkraft", "real")])
    if scenarios:
        rows = [row("Markt im Ausgangsfall", "market", str), row("Endkapital im Ausgangsfall", "closing")]
        bars = [bar("Ausgangsfall", "closing")]
        for s in scenarios:
            values = s["results"]
            rows += [[s["rate"]+" Markt p. a."] + [eur(r["closing"]) for r in values],
                     ["Abstand zu A"] + ["Referenz"] + [eur(r["endDiff"]) if r["endDiff"] is not None
                                                     else "anderer Zeitraum" for r in values[1:]],
                     ["Direkte Kosten"] + [eur(r["costs"]) for r in values],
                     ["Interne Abzüge"] + [eur(r["effect"]["removed"]) for r in values],
                     ["Wertentwicklung der Abzüge"] + [eur(r["effect"]["compound"]) for r in values],
                     ["Kapitaldifferenz je Vertrag"] + [eur(r["effect"]["impact"]) for r in values]]
            bars.append([s["rate"]] + [r["closing"] for r in values])
        section("Nur die Marktrendite ändert sich. Die Kapitaldifferenz vergleicht jeden Vertrag mit seinem Lauf ohne interne Abzüge. Negative Anteile stehen für vermiedene Verluste.", rows, bars)
    assumptions = [row(label, key, str) for label, key in [
        ("Vertrag", "mode"), ("Beginn", "start"), ("Laufzeit", "term"), ("Beitragsdauer", "duration"),
        ("Sparrate", "rate"), ("Fälligkeit", "timing"), ("Dynamik p. a.", "dynamic"),
        ("Einmalanlage", "lump"), ("Zuzahlungen", "extras"), ("Markt p. a.", "market"),
        ("Renditebasis", "basis"), ("Inflation p. a.", "inflation")]]
    state = ("Historisch" if historical else "Abgeschlossen" if payload.get("closed") else "Gespeichert")
    return dict(model=payload["model"], stamp=local_date(start), revision=revision,
                state=f"{state} · Version {revision}" if revision else "Geprüfter Entwurf · ungespeichert",
                products=items, total=len(products), sections=sections, assumptions=assumptions,
                notices=warnings, scenarios=scenarios, results=[payload["results"][i] for i in selection],
                example=any(products[i]["source"] == "Fiktives Beispiel" for i in selection))
