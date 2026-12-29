"""Temporäre Eingaben und Gegenrechnung ab dem Vergleichsstichtag."""
from dataclasses import replace
from decimal import Decimal
from . import web
from .simulation import simulate


def adjusted(products, changes):
    if not isinstance(changes, list) or len(changes) != len(products) or not any(changes):
        raise ValueError
    copies = []
    for product, patch in zip(products, changes, strict=True):
        allowed = {"market", "inflation"}
        if product["mode"] == "Neu":
            allowed.update(("rate", "months"))
        patch = web.clean(patch, allowed)
        # Nur eine bisher durchgehende Zahlung läuft automatisch bis zum neuen Ende.
        if "months" in patch and int(product["duration"]) == int(product["months"]):
            patch["duration"] = patch["months"]
        copies.append({**product, **patch})
    return copies


def cost_effect(product, summary):
    """Für Nettoannahmen bleiben die enthaltenen Fondskosten in beiden Läufen."""
    actual = web.scenario(product)
    retained = tuple(c for c in actual.costs if c.location == "external" or c.state == "included")
    # Der Kern bucht die Differenz zwischen Altvermögen und Transfer als ersten
    # internen Abzug. Vor dem Stichtag gezahlte Kosten sind kein Zahlungsstrom.
    reference = simulate(replace(actual, costs=retained, transfer=actual.initial))
    without = web.money(reference.total.closing)
    # Der Bericht stimmt die angezeigten Centwerte ab. Keine externen Zahlungen
    # oder Kreditraten ein zweites Mal vom Kapital abziehen.
    difference = Decimal(without) - Decimal(summary["closing"])
    removed = Decimal(summary["internal"]) - reference.total.internal
    return dict(without=without, removed=web.money(removed),
                compound=web.money(difference - removed), impact=web.money(difference),
                partial=bool(actual.net_components)), reference.years
