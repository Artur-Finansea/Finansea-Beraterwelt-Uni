"""Monate zählen ab 1. early liegt an Grenze m-1, late an Grenze m."""
from collections import defaultdict
from .inputs import ONE, cents, eur, integer, label, number, require


def payments(s):
    duration = s.months if s.duration is None else s.duration
    plan = defaultdict(list)
    used = set()

    def insert(month, timing, kind, value, key):
        require(key not in used, "payment", key, "Doppelte Buchungs-ID")
        used.add(key)
        if value:
            plan[month, timing].append((kind, value, key))

    insert(1, "early", "lump", eur(s.lump, "lump"), "lump")
    if s.schedule is None:
        rate = eur(s.rate, "rate")
        require(not rate or (duration and duration % s.interval == 0),
                "schedule", duration, "Expliziter Zahlungsplan für Rumpfperiode erforderlich", gap=True)
        for start in range(1, duration + 1, s.interval):
            if not rate:
                break
            increases = max(0, 1 + (start - (s.first_increase or 13)) // 12)
            amount = cents(rate * (ONE + number(s.dynamic, "dynamic")) ** increases)
            month = start if s.timing == "early" else start + s.interval - 1
            insert(month, s.timing, "regular", amount, f"rate-{month}")
    else:
        require(not eur(s.rate, "rate") and not number(s.dynamic, "dynamic"),
                "schedule", None, "Explizite Raten enthalten bereits die Dynamik")
    for kind, entries in (("regular", s.schedule or ()), ("extra", s.extras)):
        for event in entries:
            label(event.key, "payment")
            label(event.source, "source")
            integer(event.month, "month", 1, s.months)
            require(event.timing in ("early", "late"), "timing", event.timing, "Fälligkeit fehlt")
            require(event.month <= duration or (kind == "extra" and s.allow_late_extras),
                    kind, event.month, "Zahlung nach Beitragsende nicht vereinbart")
            insert(event.month, event.timing, kind, eur(event.amount, kind), event.key)
    return plan
