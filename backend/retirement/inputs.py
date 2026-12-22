"""Unveränderliche Eingaben. Geld und Sätze sind Dezimaltexte, Sätze als Bruch."""
from dataclasses import dataclass
from decimal import Context, Decimal, ROUND_HALF_UP, localcontext
import re

ZERO = Decimal(0)
ONE = Decimal(1)
PRECISION = 60
MAX_MONTHS = 1200
MAX_EVENTS = 2400
MAX_RULES = 64
MAX_AMOUNT = Decimal("100000000")


def arithmetic(extra=0):
    """Unabhängig von Rundung, Präzision und Traps des aufrufenden Programms."""
    return localcontext(Context(prec=PRECISION + extra, rounding=ROUND_HALF_UP))


class Invalid(ValueError):
    def __init__(self, field, value, reason, *, gap=False, unit=""):
        self.field, self.value, self.gap, self.unit = field, value, gap, unit
        super().__init__(reason)


def require(ok, field, value, reason, **kwargs):
    if not ok:
        raise Invalid(field, value, reason, **kwargs)


def integer(value, field, low=0, high=MAX_MONTHS):
    require(type(value) is int and low <= value <= high, field, value,
            f"Ganze Zahl von {low} bis {high} erforderlich")
    return value


def label(value, field):
    require(type(value) is str and 0 < len(value) <= 160 and value.strip(),
            field, value, "Kurze Bezeichnung fehlt")
    return value


def sequence(items, field, cls, limit=MAX_EVENTS):
    require(type(items) is tuple and len(items) <= limit, field, None,
            f"Tupel mit höchstens {limit} Einträgen erforderlich")
    require(all(type(item) is cls for item in items), field, None, "Ungültiger Eintrag")


def number(value, field, *, money=False, signed=False, maximum=ONE):
    unit = "EUR" if money else "Anteil"
    require(value is not None, field, value, "Angabe fehlt", gap=True, unit=unit)
    pattern = r"[0-9]{1,9}(\.[0-9]{1,2})?" if money else r"-?[0-9]{1,3}(\.[0-9]{1,32})?"
    require(type(value) is str and len(value) <= 40 and re.fullmatch(pattern, value),
            field, None, "Dezimaltext ohne Exponent erforderlich", unit=unit)
    amount = Decimal(value)
    upper = MAX_AMOUNT if money else maximum
    require((amount > -1 if signed else amount >= 0) and amount <= upper,
            field, value, "Wert außerhalb der Modellgrenzen", unit=unit)
    return amount


def eur(value, field):
    return number(value, field, money=True)


def cents(amount):
    with arithmetic(max(0, amount.adjusted() + 4 - PRECISION)):
        return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def root12(factor):
    with arithmetic(20):
        return factor ** (ONE / 12)


@dataclass(frozen=True)
class Payment:
    key: str
    month: int
    amount: str
    timing: str  # early / late
    source: str


@dataclass(frozen=True)
class Instalment:
    month: int
    principal: str
    interest: str
    fees: str = "0"


@dataclass(frozen=True)
class Financing:
    principal: str
    instalments: tuple[Instalment, ...]
    settlement: str | None = None  # dokumentierter Ablösebetrag am Horizont


@dataclass(frozen=True)
class Cost:
    key: str
    kind: str
    basis: str
    unit: str
    value: str | None
    location: str = "internal"
    start: int = 1
    end: int | None = None
    source: str = "Modell"
    state: str = "priced"
    included_in: str | None = None
    spread: int | None = None
    cap: int | None = None
    assessed: str | None = None
    timing: str = "late"
    book_cents: bool = False  # Nur mit Beleg bereits je Belastung runden.


@dataclass(frozen=True)
class Scenario:
    name: str
    months: int
    market: str
    costs: tuple[Cost, ...] | None  # () ist eine ausdrückliche Nullkostenannahme
    rate: str = "0"
    duration: int | None = None
    interval: int = 1
    timing: str = "late"
    dynamic: str = "0"
    first_increase: int | None = None  # Standard im synthetischen Plan: Monat 13
    initial: str = "0"
    transfer: str | None = None
    lump: str = "0"
    inflation: str = "0"
    schedule: tuple[Payment, ...] | None = None
    extras: tuple[Payment, ...] = ()
    allow_late_extras: bool = False
    financing: Financing | None = None
    guarantee: str | None = None
    guarantee_basis: str = "keine Angabe"
    tax: str = "vor Steuern"
    fund_share: str = "1"
    net_components: tuple[str, ...] = ()
    existing: bool = False
    source: str = "Modell"


def validate(s):
    require(type(s) is Scenario, "scenario", None, "Szenario erforderlich")
    for key in ("name", "source", "tax", "guarantee_basis"):
        label(getattr(s, key), key)
    integer(s.months, "months", 1)
    if s.duration is not None:
        integer(s.duration, "duration", 0, s.months)
    if s.first_increase is not None:
        integer(s.first_increase, "first_increase", 1, MAX_MONTHS + 1)
    require(integer(s.interval, "interval") in (1, 3, 6, 12), "interval", s.interval, "Intervall ungültig")
    require(s.timing in ("early", "late"), "timing", s.timing, "Fälligkeit fehlt")
    require(type(s.allow_late_extras) is bool and type(s.existing) is bool, "flags", None, "Boolean erwartet")
    if s.existing:
        require(s.source != "Modell" and s.duration is not None and s.schedule is not None
                and s.first_increase is not None, "schedule", None,
                "Bestand benötigt Quelle, Restzahlungsdauer, Dynamiktermin und expliziten Plan", gap=True)
    for k in ("rate", "lump", "initial"):
        eur(getattr(s, k), k)
    if s.transfer is not None:
        require(eur(s.transfer, "transfer") <= eur(s.initial, "initial"),
                "transfer", s.transfer, "Transfer übersteigt Ausgangswert")
    number(s.market, "market", signed=True, maximum=Decimal(10))
    number(s.inflation, "inflation", signed=True, maximum=Decimal(10))
    number(s.dynamic, "dynamic")
    number(s.fund_share, "fund_share")
    if s.guarantee is not None:
        number(s.guarantee, "guarantee")
    require(s.costs is not None, "costs", None, "Kostenangaben fehlen", gap=True)
    sequence(s.costs, "costs", Cost, MAX_RULES)
    sequence(s.net_components, "net_components", str, MAX_RULES)
    for component in s.net_components:
        label(component, "net_components")
    sequence(s.extras, "extras", Payment)
    if s.schedule is not None:
        sequence(s.schedule, "schedule", Payment)
