"""Formularfelder in die geprüften Eingabetypen von 008.2a überführen."""
from datetime import date
from decimal import Decimal
import re

from .inputs import (Cost, Financing, Instalment, Invalid, Payment, Scenario,
                     arithmetic, cents, eur, require)
from .comparison import compare

TARIFF = set("name company edition source type remuneration asset layer alphaMode alpha spread cap beta gamma piece entry extraCost trade load fund basis".split())
FIELDS = TARIFF | set("mode months duration interval timing rate dynamic lump extras initial transfer asof plan first assessed market inflation fee service location financing term principal interest fees settlement".split())
CHOICES = {
    "type": ("Police", "Depot"), "asset": ("Fonds", "ETF"),
    "mode": ("Neu", "Bestand"), "interval": ("1", "3", "6", "12"),
    "timing": ("late", "early"), "alphaMode": ("amount", "static"),
    "location": ("external", "internal"), "financing": ("Nein", "Ja"),
    "basis": ("gross", "net"), "remuneration": ("Brutto", "Netto", "Direkt"),
}


def clean(obj, allowed):
    if not isinstance(obj, dict) or obj.keys() - allowed:
        raise ValueError
    for k, v in obj.items():
        limit = 12000 if k in ("extras", "plan") else 160
        if not isinstance(v, str) or len(v) > limit or "\x00" in v:
            raise ValueError
        v.encode()
    return {k: v.strip() for k, v in obj.items()}


def missing(p):
    keys = "name source type remuneration asset mode months duration interval timing lump extras alphaMode alpha spread beta gamma piece entry extraCost trade load basis market inflation fee service location financing".split()
    if p.get("basis") != "net":
        keys.append("fund")
    if p.get("mode") == "Bestand":
        keys.extend(["initial", "transfer", "asof", "first", "plan"])
        if p.get("alphaMode") == "static":
            keys.append("assessed")
    else:
        keys.extend(["rate", "dynamic"])
    if p.get("financing") == "Ja":
        keys.extend(["term", "principal", "interest", "fees", "settlement"])
    if p.get("alphaMode") == "static":
        keys.append("cap")
    return [k for k in keys if not p.get(k)]


def scenario(p):
    def amount(k, raw=None):
        value = (p[k] if raw is None else raw).replace(",", ".")
        eur(value, k)
        return value

    def integer(k, raw=None):
        text = p[k] if raw is None else raw
        require(re.fullmatch(r"[0-9]{1,4}", text) and int(text) <= 1200, k, text,
                "Ganze Monatszahl bis 1.200 eingeben")
        return int(text)

    def percent(k):
        value = p[k].replace(",", ".")
        require(re.fullmatch(r"-?[0-9]{1,4}(\.[0-9]{1,30})?", value), k, value,
                "Prozentzahl ohne Tausendertrennzeichen eingeben")
        return format(Decimal(value) / 100, "f")

    def events(k):
        if p[k] == "0":
            return ()
        result = []
        for i, part in enumerate(p[k].split(";")):
            pair = part.strip().split(":")
            require(len(pair) == 2, k, None, "Monat:Betrag angeben oder 0 für keine Zahlung")
            result.append(Payment(f"{k}-{i}", integer(k, pair[0].strip()),
                                  amount(k, pair[1].strip()), p["timing"], p["source"]))
        return tuple(result)

    for k, allowed in CHOICES.items():
        require(p[k] in allowed, k, None, "Bitte unterstützte Option wählen")
    existing = p["mode"] == "Bestand"
    if existing:
        try:
            date.fromisoformat(p["asof"])
        except ValueError:
            raise Invalid("asof", None, "Stichtag prüfen") from None
    source = p["source"]
    static = p["alphaMode"] == "static"
    rules = [Cost("alpha", "alpha", p["alphaMode"], "rate" if static else "eur",
                  percent("alpha") if static else amount("alpha"), source=source,
                  spread=integer("spread"), cap=integer("cap") if static else None,
                  assessed=amount("assessed") if existing and static else None)]
    for key, kind, base, unit in [
        ("beta", "beta", "regular", "rate"), ("entry", "entry", "lump", "rate"),
        ("extraCost", "entry", "extra", "rate"), ("gamma", "gamma", "after_growth", "nominal"),
        ("trade", "trade", "budget", "rate"), ("load", "load", "budget", "rate")
    ]:
        rules.append(Cost(key, kind, base, unit, percent(key), source=source))
    net = p["basis"] == "net"
    rules.append(Cost("fund", "fund", "fund_assets", "nominal", None if net else percent("fund"),
                      source=source, state="included" if net else "priced",
                      included_in="market" if net else None))
    rules.append(Cost("piece", "piece", "fixed", "distributed", amount("piece"), source=source))
    rules.append(Cost("service", "service", "fixed", "monthly_eur", amount("service"),
                      location=p["location"], source=source))
    loan = None
    if p["financing"] == "Ja":
        require(p["location"] == "external", "location", None, "Finanzierung nur extern möglich")
        term = integer("term")
        require(0 < term <= integer("months"), "term", term, "Innerhalb der Laufzeit wählen")
        loan = Financing(amount("fee"), tuple(
            Instalment(i, amount("principal"), amount("interest"), amount("fees"))
            for i in range(1, term + 1)), amount("settlement"))
    else:
        rules.append(Cost("fee", "fee", "fixed", "once", amount("fee"),
                          location=p["location"], timing="early", source=source))
    return Scenario(p["name"], integer("months"), percent("market"), tuple(rules),
                    duration=integer("duration"), interval=integer("interval"), timing=p["timing"],
                    rate="0" if existing else amount("rate"), dynamic="0" if existing else percent("dynamic"),
                    initial=amount("initial") if existing else "0",
                    transfer=amount("transfer") if existing else None,
                    first_increase=integer("first") if existing else 13,
                    schedule=events("plan") if existing else None, existing=existing,
                    extras=events("extras"), lump=amount("lump"), inflation=percent("inflation"),
                    net_components=("fund",) if net else (), financing=loan, source=source)


def money(x):
    return str(cents(x)) if x is not None else None


def period(row):
    return {k: money(getattr(row, k)) for k in ("opening", "paid", "internal", "external", "growth", "closing")}


def summary(r):
    return dict(**period(r.total), expense=money(r.expense), costs=money(r.total_costs),
                explicit=money(r.explicit_costs), gain=money(r.customer_gain),
                real=money(r.real_capital), settlement=money(r.settlement),
                annual=None if r.irr.annual is None else format(r.irr.annual * 100, ".4f"),
                yieldStatus=r.irr.status)


def details(r):
    months = [dict(**period(m), entries=[]) for m in r.months]
    for b in r.bookings:
        if b.amount:
            months[b.month - 1]["entries"].append([b.key if b.account in ("external", "internal") else b.kind,
                                                   b.timing, b.account, money(b.amount)])
    return dict(years=[period(y) for y in r.years], months=months,
                breakdown={k: money(v) for (_, _, k), v in r.total.costs.items() if v})


def check(products):
    errors, variants = [], []
    invalid = False
    for i, p in enumerate(products):
        gaps = missing(p)
        if gaps:
            errors.extend(dict(index=i, field=k, effect="Angabe fehlt") for k in gaps)
            continue
        try:
            variants.append(scenario(p))
        except Invalid as exc:
            invalid = True
            errors.append(dict(index=i, field=exc.field, effect=str(exc)))
    if errors:
        return None, errors, invalid
    comparison = compare(tuple(variants))
    for n in comparison.notices:
        index = max(i for i, s in enumerate(variants) if s.name == n.variant)
        field = n.field
        if n.level != "warning":
            field = {"schedule": "plan" if variants[index].existing else "duration",
                     "first_increase": "first", "outstanding_alpha": "spread",
                     "month": "extras", "extra": "extras"}.get(field, field)
        errors.append(dict(index=index, field=field, effect=n.effect,
                           delta=money(n.delta) if n.unit.startswith("EUR") else None))
    return comparison, errors, False
