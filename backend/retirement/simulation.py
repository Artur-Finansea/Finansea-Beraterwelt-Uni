"""Monatliche Buchungen mit unabhängigen Salden für Vertrag und Kunde."""
from dataclasses import dataclass
from decimal import Decimal
from .inputs import ONE, ZERO, arithmetic, cents, validate, eur, number, root12
from .schedule import payments
from .costs import (CAPITAL, Shortfall, active, validate_rules, fixed_payments,
                    financed_payments, capital_rate, purchase_costs)
from .metrics import Yield, customer_flows, effective_yield


@dataclass(frozen=True)
class Booking:
    month: int
    timing: str
    kind: str
    key: str
    account: str
    amount: Decimal
    source: str = ""

    @property
    def boundary(self):
        return self.month - (self.timing == "early")


@dataclass(frozen=True)
class Period:
    first: int
    last: int
    opening: Decimal
    closing: Decimal
    paid: Decimal
    external: Decimal
    internal: Decimal
    growth: Decimal
    costs: dict
    balance_error: Decimal


@dataclass(frozen=True)
class Ledger:
    """Interner Buchungsnachweis zur Prüfung von Deckung und Kundenbudget."""
    months: tuple[Period, ...]
    years: tuple[Period, ...]
    total: Period
    bookings: tuple[Booking, ...]
    outflows: tuple[Decimal, ...]
    expense: Decimal
    outstanding_alpha: Decimal
    settlement: Decimal | None
    transfer_loss: Decimal


@dataclass(frozen=True)
class Result(Ledger):
    flows: tuple[Decimal, ...] | None
    economic_input: Decimal
    explicit_costs: Decimal
    total_costs: Decimal | None
    contract_gain: Decimal
    customer_gain: Decimal | None
    real_capital: Decimal
    irr: Yield


def summarize(first, last, opening, closing, bookings):
    accounts = dict(paid=ZERO, internal=ZERO, external=ZERO, growth=ZERO)
    costs = {}
    for entry in bookings:
        accounts[entry.account] += entry.amount
        if entry.account in ("internal", "external"):
            key = (entry.account, entry.kind, entry.key)
            costs[key] = costs.get(key, ZERO) + entry.amount
    expected = opening + accounts["paid"] + accounts["growth"] - accounts["internal"]
    error = closing - expected
    scale = max(ONE, abs(opening), abs(closing), accounts["paid"], accounts["internal"])
    if abs(error) > scale * Decimal("1e-50"):
        raise ArithmeticError(f"Saldoabweichung in {first}–{last}")
    return Period(first, last, opening, closing, **accounts, costs=costs, balance_error=error)


def simulate(s):
    with arithmetic():
        return evaluate(s, build_ledger(s))


def build_ledger(s):
    validate(s)
    plan = payments(s)
    rules = validate_rules(s)
    fixed, outstanding = fixed_payments(s, rules)
    loan, debt = financed_payments(s)
    capital = [(c, capital_rate(c)) for c in rules if c.unit in CAPITAL]
    q = root12(ONE + number(s.market, "market", signed=True, maximum=Decimal(10)))
    initial = eur(s.initial, "initial")
    loss = ZERO if s.transfer is None else initial - eur(s.transfer, "transfer")
    balance = initial
    log, months, years = [], [], []
    outflows = [ZERO] * (s.months + 1)
    year_start = 0

    def book(account, kind, key, amount, timing, source=""):
        nonlocal balance
        entry = Booking(m, timing, kind, key, account, amount, source)
        if account in ("paid", "external"):
            outflows[entry.boundary] += amount
        if account != "external":
            balance += -amount if account == "internal" else amount
            if balance < 0:
                raise Shortfall(key, m, -balance)
        log.append(entry)

    def pay(timing):
        for kind, amount, key in plan.get((m, timing), ()):
            book("paid", kind, key, amount, timing)
            for c, cost in purchase_costs(kind, amount, m, rules):
                book(c.location, c.kind, c.key, cost, timing, key)
        for c, cost in fixed.get((m, timing), ()):
            book(c.location, c.kind, c.key, cost, timing)

    for m in range(1, s.months + 1):
        start = len(log)
        opening = balance
        if m == 1 and loss:
            book("internal", "transfer", "transfer", loss, "early")
        pay("early")
        invested = balance
        book("growth", "market", "market", invested * (q - ONE), "late")
        gross = balance
        # Alle Bezugsgrößen vor dem ersten kapitalabhängigen Abzug einfrieren.
        bases = {"after_growth": gross, "opening": invested, "average": (invested + gross) / 2,
                 "fund_assets": gross * Decimal(s.fund_share)}
        for rule, factor in capital:
            if active(rule, m):
                cost = bases[rule.basis] * factor
                book(rule.location, rule.kind, rule.key, cents(cost) if rule.book_cents else cost, "late")
        pay("late")
        if m in loan:
            for name, value in zip(("principal", "interest", "fees"), loan[m], strict=True):
                book("external", "financing", name, value, "late")
        months.append(summarize(m, m, opening, balance, log[start:]))
        if m % 12 == 0 or m == s.months:
            first = 12 * len(years) + 1
            years.append(summarize(first, m, months[first-1].opening, balance, log[year_start:]))
            year_start = len(log)

    total = summarize(1, s.months, initial, balance, log)
    return Ledger(tuple(months), tuple(years), total, tuple(log), tuple(outflows),
                  total.paid + total.external, outstanding, debt, loss)


def evaluate(s, ledger):
    total = ledger.total
    initial, balance = total.opening, total.closing
    debt, expense = ledger.settlement, ledger.expense
    inflation = ONE + Decimal(s.inflation)
    explicit = total.internal + total.external
    partial = bool(s.net_components or ledger.outstanding_alpha or debt is None or debt)
    flows = None if debt is None else customer_flows(initial, ledger.outflows, balance, debt)
    irr = Yield("unresolved_debt") if flows is None else effective_yield(flows)
    real = balance / (root12(inflation) ** s.months)
    return Result(**vars(ledger), flows=flows, economic_input=initial + expense,
                  explicit_costs=explicit, total_costs=None if partial else explicit,
                  contract_gain=balance - initial - total.paid,
                  customer_gain=None if debt is None else balance - initial - expense - debt,
                  real_capital=real, irr=irr)
