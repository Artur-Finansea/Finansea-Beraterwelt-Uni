"""Vorabprüfung für eine Vorschau oder bis zu fünf Varianten. Erste ist Referenz."""
from dataclasses import dataclass
from decimal import Decimal
from . import VERSION
from .inputs import Invalid, Scenario, ZERO, arithmetic, require, sequence
from .costs import Shortfall
from .simulation import build_ledger, evaluate
from .metrics import difference


@dataclass(frozen=True)
class Notice:
    level: str
    variant: str
    field: str
    reference: object
    value: object
    unit: str
    effect: str
    delta: Decimal | None = None
    percent: Decimal | None = None


@dataclass(frozen=True)
class Confirmation:
    version: str
    inputs: tuple[Scenario, ...]
    warnings: tuple[Notice, ...]
    reason: str


@dataclass(frozen=True)
class Comparison:
    status: str
    inputs: tuple
    notices: tuple
    results: tuple = ()
    differences: tuple = ()

    def confirm(self, reason):
        require(self.status == "confirmation_required" and type(reason) is str and
                0 < len(reason) <= 500 and reason.strip(), "confirmation", None,
                "Nur vollständige Warnungen mit Begründung bestätigen")
        return Confirmation(VERSION, self.inputs, self.notices, reason)


FIELDS = {
    "months": ("Monate", "Abweichender Ablaufhorizont"),
    "duration": ("Monate", "Beiträge enden zu unterschiedlichen Zeiten"),
    "interval": ("Monate", "Abweichende Zahlweise"),
    "timing": ("Monatsgrenze", "Unterschiedliche Verzinsungsdauer"),
    "first_increase": ("Monat", "Dynamik beginnt zu anderem Zeitpunkt"),
    "rate": ("EUR je Fälligkeit", "Sparraten unterscheiden sich"),
    "lump": ("EUR", "Unterschiedliche Einmalzahlung"),
    "initial": ("EUR", "Abweichendes Ausgangskapital"),
    "transfer": ("EUR", "Unterschiedliches übertragbares Kapital"),
    "dynamic": ("Anteil p.a.", "Abweichende Beitragssteigerung"),
    "market": ("Anteil p.a.", "Marktannahme beeinflusst den Endwert"),
    "inflation": ("Anteil p.a.", "Kaufkraft nicht unmittelbar vergleichbar"),
    "guarantee": ("Anteil", "Abweichende Garantieannahme ohne Garantieberechnung"),
    "guarantee_basis": ("Bezug", "Unterschiedliche Garantiegrundlage"),
    "tax": ("Annahme", "Nur Vorsteuervergleich verfügbar"),
    "net_components": ("Kostenarten", "Unterschiedliche Renditebasis"),
}


def field_value(s, key):
    value = getattr(s, key)
    if key == "duration" and value is None:
        return s.months
    if key == "first_increase" and value is None:
        return 13
    if key == "transfer" and value is None:
        return Decimal(s.initial)
    if key in ("market", "inflation", "dynamic", "lump", "initial", "transfer", "guarantee", "rate"):
        return Decimal(value) if value is not None else None
    return value


def warnings(a, b, x, y):
    items = []

    def check(field, av, bv, unit, effect):
        if av == bv:
            return
        delta, pct = None, None
        if isinstance(av, (int, Decimal)) and isinstance(bv, (int, Decimal)):
            delta, pct = difference(Decimal(av), Decimal(bv))
        items.append(Notice("warning", b.name, field, av, bv, unit, effect, delta, pct))

    for key, (unit, effect) in FIELDS.items():
        check(key, field_value(a, key), field_value(b, key), unit, effect)

    def postings(result, kinds):
        return tuple(sorted((e.month, e.timing, e.amount, e.account) for e in result.bookings
                            if e.kind in kinds and e.amount))

    for kind in ("extra", "regular"):
        check(kind, postings(x, (kind,)), postings(y, (kind,)), "Monat, Phase, EUR, Konto",
              "Abweichende Zuzahlungen" if kind == "extra" else "Abweichende Beitragsreihe")
    fees = ("service", "fee", "financing")
    check("fees", postings(x, fees), postings(y, fees), "Monat, Phase, EUR, Konto",
          "Honorare oder Finanzierung weichen ab")
    if a.financing != b.financing:
        check("financing", a.financing, b.financing, "EUR und Monate",
              "Die Aufteilung in Tilgung, Zinsen oder Gebühren weicht ab")
    check("paid", x.total.paid, y.total.paid, "EUR", "Unterschiedliche Einzahlungen beeinflussen das Kapital")
    check("expense", x.expense, y.expense, "EUR", "Unterschiedlicher gesamter Kundenaufwand")
    check("outflows", x.outflows, y.outflows, "EUR je Monatsgrenze", "Kundenzahlungspläne unterscheiden sich")
    check("settlement", x.settlement, y.settlement, "EUR", "Abweichende Ablösung am Horizont")
    return items


def differences(a, b):
    values = {key: difference(getattr(a, key), getattr(b, key)) for key in
              ("expense", "economic_input", "total_costs", "explicit_costs", "contract_gain",
               "customer_gain", "real_capital", "transfer_loss")}
    for key in ("paid", "growth", "internal", "external", "closing"):
        values[key] = difference(getattr(a.total, key), getattr(b.total, key))
    values["yield_points"] = (None if a.irr.annual is None or b.irr.annual is None
                              else (b.irr.annual - a.irr.annual) * 100)
    return values


def compare(variants, confirmation=None):
    """Prüft auch Deckung und kapitalabhängige Gebühren vor Ergebnisfreigabe."""
    with arithmetic():
        return _compare(variants, confirmation)


def _compare(variants, confirmation):
    sequence(variants, "variants", Scenario, 5)
    require(variants, "variants", 0, "Mindestens eine Variante erforderlich")
    ledgers, notices, names = [], [], set()
    for i, s in enumerate(variants, 1):
        try:
            result = build_ledger(s)
            require(s.name not in names, "name", s.name, "Variantennamen müssen eindeutig sein")
            names.add(s.name)
            ledgers.append(result)
            if result.settlement is None:
                notices.append(Notice("gap", s.name, "settlement", None, None, "EUR",
                                      "Restschuld offen, Kundenrendite und Kundenertrag gesperrt"))
            if result.outstanding_alpha:
                notices.append(Notice("gap", s.name, "outstanding_alpha", ZERO, result.outstanding_alpha,
                                      "EUR", "Offene Abschlusskosten nach Ablauf klären"))
        except Invalid as exc:
            name = s.name if type(s.name) is str and len(s.name) <= 160 else str(i)
            notices.append(Notice("gap" if exc.gap else "error", name, exc.field, None,
                                  exc.value, exc.unit or "Eingabe", str(exc)))
        except Shortfall as exc:
            notices.append(Notice("error", s.name, exc.rule, ZERO, exc.missing, "EUR", str(exc)))
    if notices:
        status = "error" if any(n.level == "error" for n in notices) else "incomplete"
        partial = ()
        if status == "incomplete" and len(ledgers) == 1 == len(variants):
            partial = (evaluate(variants[0], ledgers[0]),)
        return Comparison(status, variants, tuple(notices), partial)
    for s, result in zip(variants[1:], ledgers[1:], strict=True):
        notices.extend(warnings(variants[0], s, ledgers[0], result))
    if notices and not (type(confirmation) is Confirmation and type(confirmation.reason) is str
                        and confirmation.reason.strip() and len(confirmation.reason) <= 500
                        and confirmation == Confirmation(VERSION, variants, tuple(notices), confirmation.reason)):
        return Comparison("confirmation_required", variants, tuple(notices))
    results = tuple(evaluate(s, ledger) for s, ledger in zip(variants, ledgers, strict=True))
    return Comparison("ok", variants, tuple(notices), results,
                      tuple(differences(results[0], x) for x in results[1:]))
