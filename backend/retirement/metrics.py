"""Kennzahlen aus saldierten Zahlungen an den Monatsgrenzen."""
from dataclasses import dataclass
from decimal import Decimal
from .inputs import MAX_MONTHS, ONE, ZERO, arithmetic, require, sequence


@dataclass(frozen=True)
class Yield:
    status: str
    annual: Decimal | None = None
    roots: tuple[Decimal, ...] = ()
    residual: Decimal | None = None
    width: Decimal | None = None


def customer_flows(initial, outflows, payout, settlement=ZERO):
    flows = [-x for x in outflows]
    flows[0] -= initial
    flows[-1] += payout - settlement
    return tuple(flows)


def _quadratic(entries):
    # Drei gleich weit entfernte Zahlungen bilden ein Polynom in q**Abstand.
    (a, x), (b, y), (c, z) = entries
    if b - a != c - b:
        return Yield("unsupported_sign_changes")
    discriminant = y * y - 4 * x * z
    if discriminant < 0:
        return Yield("no_root")
    root = discriminant.sqrt()
    factors = ((-y - root) / (2*x), (-y + root) / (2*x))
    rates = tuple(sorted({f ** (ONE / (b - a)) - ONE for f in factors if f > 0}))
    if not discriminant:
        return Yield("repeated_root", roots=rates)
    return Yield("multiple_roots" if len(rates) == 2 else "unsupported_sign_changes", roots=rates)


def effective_yield(flows):
    """IRR, keine geratene Rendite bei fehlender Eindeutigkeit."""
    sequence(flows, "flows", Decimal, MAX_MONTHS + 1)
    require(all(v.is_finite() and len(v.as_tuple().digits) <= 120 and
                abs(v.as_tuple().exponent) <= 5000 for v in flows),
            "flows", None, "Ungültige Zahlungsreihe")
    entries = [(t, v) for t, v in enumerate(flows) if v]
    signs = [v > 0 for _, v in entries]
    changes = sum(a != b for a, b in zip(signs, signs[1:]))
    if not changes:
        return Yield("indeterminate" if not entries else "no_sign_change")
    with arithmetic(24):
        if changes > 1:
            if len(entries) == 3:
                return _quadratic(entries)
            return Yield("unsupported_sign_changes")

        def npv(factor):
            discount = ONE / factor
            value = ZERO
            for flow in reversed(flows):
                value = value * discount + flow
            return value if signs[-1] else -value

        # Bei einem Vorzeichenwechsel ist der Kapitalwert links der Lösung positiv.
        low = high = ONE
        start = npv(ONE)
        if start == 0:
            return Yield("ok", ZERO, residual=ZERO, width=ZERO)
        for _ in range(160):
            if start > 0:
                high *= 2
                if npv(high) <= 0:
                    break
            else:
                low /= 2
                if npv(low) >= 0:
                    break
        else:
            return Yield("not_converged")
        for _ in range(300):
            mid = (low + high) / 2
            value = npv(mid)
            if value == 0:
                low = high = mid
            elif value > 0:
                low = mid
            else:
                high = mid
            width = high ** 12 - low ** 12
            if abs(value) < Decimal("0.005") and width < Decimal("1e-12"):
                return Yield("ok", mid ** 12 - ONE, residual=abs(value), width=width)
        return Yield("not_converged")


def difference(a, b):
    if a is None or b is None:
        return None, None
    delta = b - a
    return delta, delta * 100 / a if a > 0 else None
