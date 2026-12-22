"""Kostenregeln prüfen und feste sowie finanzierte Zahlungen vorbereiten."""
from collections import defaultdict
from decimal import Decimal
from .inputs import (Financing, Instalment, ONE, ZERO, cents, eur, integer, label,
                     number, require, root12, sequence)

CAPITAL = ("monthly", "nominal", "effective")
RULES = {
    "alpha": {"static": ("rate",), "amount": ("eur",)},
    "beta": {"regular": ("rate",)},
    "entry": {"lump": ("rate",), "extra": ("rate",)},
    "trade": {"budget": ("rate", "eur")},
    "load": {"nav": ("rate",), "budget": ("rate",)},
    "gamma": {"after_growth": CAPITAL, "opening": CAPITAL, "average": CAPITAL},
    "fund": {"fund_assets": CAPITAL},
    "piece": {"fixed": ("annual", "distributed", "monthly_eur", "once")},
    "fee": {"fixed": ("once",)},
    "service": {"fixed": ("monthly_eur", "annual", "distributed", "once"),
                "after_growth": CAPITAL},
}


def active(c, month):
    return c.start <= month <= (c.end or 1200)


def component(c):
    return (c.kind, c.basis if c.kind == "entry" else "")


def validate_rules(s):
    rules = {}
    covered = set()
    for c in s.costs:
        label(c.key, "cost.key")
        label(c.source, "source")
        require(c.key not in rules and c.key != "market", "cost.key", c.key, "ID bereits belegt")
        require(type(c.kind) is str and type(c.basis) is str and
                c.unit in RULES.get(c.kind, {}).get(c.basis, ()), c.key, c.kind, "Basis oder Einheit ungültig")
        require(c.state in ("priced", "zero", "included", "na", "unknown"), c.key, c.state, "Kostenstatus ungültig")
        require(c.location in ("internal", "external"), c.key, c.location, "Zahlungsort fehlt")
        require(type(c.book_cents) is bool, c.key, None, "Buchungsregel ungültig")
        require(not c.book_cents or c.source != "Modell", c.key, None,
                "Abweichende Centbuchung nur mit Quelle", gap=True)
        require(c.timing in ("early", "late"), c.key, c.timing, "Zeitpunkt ungültig")
        if c.timing == "early":
            require(c.basis == "fixed", c.key, c.timing, "Nur feste Gebühren mit eigener Frühfälligkeit")
        integer(c.start, c.key, 1, s.months)
        end = integer(c.end if c.end is not None else s.months, c.key, c.start, s.months)
        if c.kind == "alpha":
            integer(c.spread, c.key)
            if c.cap is not None:
                integer(c.cap, c.key, 1)
            if c.assessed is not None:
                eur(c.assessed, c.key)
            require(c.start == 1 and c.end is None and
                    (c.basis == "static" or (c.cap is None and c.assessed is None)),
                    c.key, None, "Alpha ab Beginn, Kappung nur bei Beitragssumme")
        else:
            require(c.cap is None and c.spread is None and c.assessed is None,
                    c.key, None, "Bewertungsparameter nur für Alpha")
        if c.state == "included":
            label(c.included_in, c.key)
        else:
            require(c.included_in is None, c.key, None, "Unzulässige Kostenreferenz")
        if c.value is not None:
            v = eur(c.value, c.key) if c.unit in ("eur", "once", "monthly_eur", "annual", "distributed") else number(c.value, c.key)
            require(c.state not in ("zero", "na") or not v, c.key, c.value, "Widerspruch zum Kostenstatus")
        require(c.state != "unknown" and not (c.state in ("priced", "zero") and c.value is None),
                c.key, None, "Kostenangabe fehlt", gap=True)
        if c.kind in s.net_components:
            require(c.state == "included" and c.included_in == "market", c.key, c.kind,
                    "Bereits in Marktrendite enthalten")
        until = c.start if c.unit == "once" else end
        for m in range(c.start, until + 1):
            slot = (component(c), m)
            require(slot not in covered, c.key, m, "Überlappende Kostenregeln")
            covered.add(slot)
        rules[c.key] = c

    for c in rules.values():
        seen = set()
        parent = c
        while parent.state == "included":
            require(parent.key not in seen, c.key, None, "Zirkuläre Kostenreferenz")
            seen.add(parent.key)
            if parent.included_in == "market":
                require(parent.kind in s.net_components, parent.key, None, "Renditebasis ohne Nachweis")
                break
            target = rules.get(parent.included_in)
            require(target and target.state in ("priced", "included") and
                    target.start <= parent.start and (target.end or s.months) >= (parent.end or s.months),
                    c.key, None, "Übergeordnete Kosten fehlen im Zeitraum")
            parent = target
    require(set(s.net_components) == {c.kind for c in rules.values() if c.included_in == "market"},
            "net_components", None, "Enthaltene Kosten dokumentieren", gap=True)
    return [c for c in rules.values() if c.state == "priced"]


def split(total, count, index):
    whole, remainder = divmod(int(total * 100), count)
    return Decimal(whole + (index < remainder)) / 100


def alpha_total(s, c):
    if c.basis == "amount":
        return eur(c.value, c.key)
    duration = s.months if s.duration is None else s.duration
    assessed = min(duration, c.cap or duration)
    if c.assessed is None:
        require(s.schedule is None and assessed % s.interval == 0,
                c.key, assessed, "Belegte Bewertungssumme erforderlich", gap=True)
        basis = eur(s.rate, "rate") * (assessed // s.interval)
    else:
        require(c.source != "Modell", c.key, None, "Beleg für Bewertungssumme fehlt", gap=True)
        basis = eur(c.assessed, c.key)
    return cents(basis * number(c.value, c.key))


def fixed_payments(s, rules):
    fixed = defaultdict(list)
    outstanding = ZERO
    for c in rules:
        if c.kind == "alpha":
            total = alpha_total(s, c)
            if c.spread == 0:
                fixed[1, "early"].append((c, total))
            else:
                outstanding += total
                for m in range(1, min(c.spread, s.months) + 1):
                    amount = split(total, c.spread, m - 1)
                    fixed[m, "late"].append((c, amount))
                    outstanding -= amount
        if c.basis != "fixed":
            continue
        value = eur(c.value, c.key)
        for m in range(c.start, (c.end or s.months) + 1):
            offset = m - c.start
            if c.unit == "once" and offset:
                break
            if c.unit == "annual" and offset % 12 != 11:
                continue
            amount = split(value, 12, offset % 12) if c.unit == "distributed" else value
            fixed[m, c.timing].append((c, amount))
    return fixed, outstanding


def financed_payments(s):
    loan = s.financing
    if loan is None:
        return {}, ZERO
    require(type(loan) is Financing, "financing", None, "Finanzierungsplan erforderlich")
    require(not any(c.kind == "fee" and c.state == "priced" for c in s.costs),
            "fee", None, "Finanziertes Honorar nicht erneut buchen")
    principal = eur(loan.principal, "principal")
    sequence(loan.instalments, "instalments", Instalment, s.months)
    payments = {}
    for part in loan.instalments:
        m = integer(part.month, "financing.month", 1, s.months)
        require(m not in payments, "financing", m, "Doppelte Rate")
        paid = eur(part.principal, "principal")
        principal -= paid
        require(principal >= 0, "principal", paid, "Tilgung übersteigt Honorar")
        payments[m] = (paid, eur(part.interest, "interest"), eur(part.fees, "fees"))
    if loan.settlement is None:
        return payments, None if principal else ZERO
    settlement = eur(loan.settlement, "settlement")
    require((principal > 0) == (settlement > 0), "settlement", settlement, "Widerspruch zur Restschuld")
    return payments, settlement


def capital_rate(c):
    value = number(c.value, c.key)
    if c.unit == "effective":
        return ONE - root12(ONE - value)
    return value / 12 if c.unit == "nominal" else value


def purchase_costs(kind, amount, month, rules):
    """Beta vor Handel, Aufschlag zuletzt. Externe Zahlungen mindern kein Budget."""
    budget = amount
    for stage in ("entry", "trade", "load"):
        for c in rules:
            if not active(c, month):
                continue
            if stage == "entry":
                if c.kind not in ("beta", "entry") or c.basis != kind:
                    continue
            elif c.kind != stage:
                continue
            value = Decimal(c.value)
            if c.unit == "eur":
                cost = value
            elif c.basis == "nav":
                cost = budget - budget / (ONE + value)
            else:
                cost = budget * value
            if c.book_cents:
                cost = cents(cost)
            if c.location == "internal":
                budget -= cost
                if budget < 0:
                    raise Shortfall(c.key, month, -budget)
            yield c, cost


class Shortfall(ValueError):
    def __init__(self, rule, month, missing):
        self.rule, self.month, self.missing = rule, month, missing
        super().__init__(f"Unterdeckung bei {rule} in Monat {month}: {missing} EUR")
