"""Beiträge als Dezimalstrings. Positive Differenz bedeutet Mehrkosten."""
from decimal import Decimal, ROUND_HALF_UP
import re

FACTORS = {"Monatlich": 12, "Vierteljährlich": 4, "Halbjährlich": 2, "Jährlich": 1}
ACTIONS = ("Beibehalten", "Wechseln", "Anpassen", "Neu abschließen", "Kündigen", "Prüfen", "Zurückstellen")
RATINGS = ("Unbekannt", "Verbesserung", "Unverändert", "Verschlechterung", "Nicht vergleichbar")
ZERO = Decimal(0)


def money(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{1,9}([.,][0-9]{1,2})?", value):
        raise ValueError("Geldbeträge bitte positiv mit höchstens zwei Nachkommastellen eingeben.")
    return Decimal(value.replace(",", "."))


def rounded(value):
    if value is None:
        return None
    result = value.quantize(Decimal(".01"), rounding=ROUND_HALF_UP)
    return str(result or Decimal("0.00"))


def annual(item):
    if item["status"] in ("Beantragt", "Beendet", "Beitragsfrei"):
        return ZERO
    return money(item["premium"]) * FACTORS[item["frequency"]] if item["premium"] else None


def metrics(old, new):
    change = None if None in (old, new) else new - old
    return dict(before=rounded(old), after=rounded(new), delta=rounded(change),
                monthly=[rounded(x / 12 if x is not None else None) for x in (old, new, change)],
                percent=rounded(change * 100 / old if old and change is not None else None),
                five=rounded(change * 5 if change is not None else None))


def totals(pairs):
    def total(side):
        values = [pair[side] for pair in pairs]
        return None if None in values else sum(values, ZERO)
    return metrics(total(0), total(1))


def compare(contracts, actions):
    by_id = {a["contract"]: a for a in actions if a["contract"]}
    items = [(c, by_id.get(c["id"])) for c in contracts]
    items.extend((None, a) for a in actions if not a["contract"])
    rows, groups, pairs = [], {}, []
    for c, a in items:
        old = annual(c) if c else ZERO
        new = old
        if a and a["action"] in ("Wechseln", "Anpassen", "Neu abschließen"):
            new = annual(dict(a, status="Aktiv"))
        elif a and a["action"] == "Kündigen":
            new = ZERO
        sector = (c or a)["sector"]
        pairs.append((old, new))
        groups.setdefault(sector, []).append((old, new))
        features = {f["label"]: f["value"] for f in c["features"]} if c else {}
        proposed = {f["label"]: f for f in a["features"]} if a else {}
        differences = []
        for label in dict.fromkeys([*features, *proposed]):
            feature = proposed.get(label, {})
            differences.append(dict(label=label, old=features.get(label, "Unbekannt"),
                                    new=feature.get("value", "Unbekannt"),
                                    rating=feature.get("rating", "Unbekannt")))
        rows.append(dict(current=c, proposal=a, sector=sector, differences=differences, **metrics(old, new)))
    return dict(rows=rows, sectors=[dict(sector=k, **totals(v)) for k, v in groups.items()],
                **totals(pairs))
