"""Zusätzliche Freigabefälle, Abgrenzungen und Schutz vor falschen Vergleichen."""
from dataclasses import replace
from decimal import Decimal as D, ROUND_DOWN, localcontext
import pytest

from backend.retirement.inputs import (Cost, Financing, Instalment, Invalid, Payment,
                                       Scenario, cents, number)
from backend.retirement.metrics import difference
from backend.retirement.simulation import simulate
from backend.retirement.comparison import compare

BASE = Scenario("A", 12, "0", (), rate="100")
FEE = Cost("fee", "fee", "fixed", "once", "120", location="external", timing="early")
GAMMA = Cost("gamma", "gamma", "after_growth", "monthly", "0.001")


def mismatches(b):
    preview = compare((BASE,b))
    assert preview.status == "confirmation_required" and not preview.results
    return {n.field: n for n in preview.notices}


def test_different_budget_and_same_budget_different_dates():
    b = replace(BASE, name="B",costs=(FEE,))
    messages = mismatches(b)
    assert messages["expense"].delta == 120
    assert messages["expense"].percent == 10
    assert "fees" in messages and "paid" not in messages
    messages = mismatches(replace(b,rate="90"))
    assert "expense" not in messages
    assert messages["outflows"].reference[0] == 0
    assert messages["outflows"].value[0] == 120
    assert messages["paid"].delta == -120
    assert "timing" in mismatches(replace(BASE,name="B",timing="early"))


def test_market_and_metadata():
    b = replace(BASE,name="B",market="0.05",months=24,duration=6,dynamic="0.03",
                guarantee="0.8",tax="Variante",lump="55",inflation="0.02")
    messages = mismatches(b)
    assert {"months","duration","market","tax","guarantee","lump","inflation","dynamic"} <= messages.keys()
    assert all(n.unit and n.effect and n.variant == "B" for n in messages.values())
    preview = compare((BASE,b))
    with pytest.raises(Invalid):
        preview.confirm("")
    approval = preview.confirm("Andere Annahmen")
    done = compare((BASE,b),approval)
    assert done.differences[0]["yield_points"].quantize(D("0.0001")) == 5
    assert compare((BASE,replace(b,source="Geändert")),approval).status == "confirmation_required"


def test_costs_cannot_be_confirmed_away():
    b = replace(BASE,name="B",market="0.05")
    approval = compare((BASE,b)).confirm("Beispiel")
    for params, status in [({"costs":None},"incomplete"),
                           ({"costs":(replace(GAMMA,state="unknown",value=None),)},"incomplete"),
                           ({"months":-1},"error")]:
        result = compare((BASE,replace(b,**params)),approval)
        assert result.status == status and not result.results
        with pytest.raises(Invalid):
            result.confirm("Trotzdem")


def test_combined_month_and_exact_bases():
    s = Scenario("A",1,"0.126825030131969720661201",(
        Cost("A","entry","lump","rate","0.02"),
        Cost("B","beta","regular","rate","0.02"),
        GAMMA, Cost("F","piece","fixed","once","5")),lump="100",rate="100")
    r = simulate(s)
    assert r.total.closing == D("191.88102")
    assert r.total.growth == D("0.98")
    assert r.total.costs["internal","gamma","gamma"] == D("0.09898")
    assert r.outflows == (100,100)
    assert r.total.balance_error == 0


def test_transfer_loss_once():
    r = simulate(replace(BASE,initial="2000",transfer="1800",rate="0"))
    assert r.transfer_loss == r.total_costs == 200
    assert r.total.closing == 1800 and r.customer_gain == -200
    assert r.expense == 0 and r.flows[0] == -2000
    assert r.irr.annual.quantize(D("0.0001")) == D("-0.1000")


def test_partial_year_and_fixed_allocation():
    piece = Cost("piece","piece","fixed","distributed","10")
    r = simulate(replace(BASE,months=14,costs=(piece,)))
    assert [(y.first,y.last,y.paid) for y in r.years] == [(1,12,1200),(13,14,200)]
    assert r.years[0].internal == 10 and r.years[1].internal == D("1.68")
    assert r.years[1].opening == r.years[0].closing
    assert r.years[-1].closing == r.total.closing
    assert all(y.balance_error == 0 for y in r.years)


def test_partial_contribution_and_alpha_basis():
    s = replace(BASE,interval=3,duration=5)
    assert compare((s,)).status == "incomplete"
    plan = (Payment("r1",3,"300","late","Test"),Payment("r2",5,"200","late","Test"))
    explicit = replace(s,rate="0",schedule=plan)
    assert simulate(explicit).total.paid == 500
    alpha = Cost("a","alpha","static","rate","0.1",cap=5,spread=2)
    s = replace(BASE,interval=3,timing="early",costs=(alpha,))
    assert compare((s,)).status == "incomplete"
    assert compare((replace(s,costs=(replace(alpha,assessed="150"),)),)).status == "incomplete"
    r = simulate(replace(s,costs=(replace(alpha,assessed="150",source="Prüfbeleg"),)))
    assert r.total.internal == 15


def test_alpha_spread_after_horizon():
    c = Cost("a","alpha","amount","eur","120",spread=24)
    s = replace(BASE,costs=(c,))
    pre = compare((s,))
    assert pre.status == "incomplete"
    assert pre.results[0].outstanding_alpha == 60
    assert pre.results[0].total.internal == 60 and pre.results[0].total_costs is None
    r = simulate(replace(s,costs=(replace(c,spread=0),),initial="120"))
    assert r.total.internal == r.months[0].internal == 120


def test_unresolved_loan_and_settlement():
    loan = Financing("120",(Instalment(1,"10","1"),))
    s = replace(BASE,financing=loan)
    result = compare((s,))
    assert result.status == "incomplete"
    r = result.results[0]
    assert r.irr.status == "unresolved_debt" and r.irr.annual is r.customer_gain is r.flows is None
    assert r.total.closing == 1200 and r.expense == 1211 and r.total_costs is None
    resolved = simulate(replace(s,financing=replace(loan,settlement="110")))
    # 1.200 Auszahlung minus 100 letzte Sparrate minus 110 Ablösung.
    assert resolved.customer_gain == -121 and resolved.flows[-1] == 990
    assert compare((replace(s,costs=(FEE,)),)).status == "error"
    assert compare((replace(s,financing=Financing("9",loan.instalments)),)).status == "error"


def test_double_costs_included_chains_and_cycles():
    fund = Cost("F","fund","fund_assets","monthly",None,state="included",included_in="gamma")
    s = replace(BASE,costs=(GAMMA,fund))
    assert simulate(s).total.internal == simulate(replace(BASE,costs=(GAMMA,))).total.internal
    for other in (replace(GAMMA,state="included",included_in="F"),replace(GAMMA,key="X"),
                  replace(GAMMA,end=4)):
        assert compare((replace(s,costs=(other,fund)),)).status == "error"
    net = replace(s,costs=(replace(fund,included_in="market"),),net_components=("fund",))
    r = simulate(net)
    assert r.total.internal == 0 and r.total_costs is None
    assert simulate(replace(BASE,costs=(replace(GAMMA,state="zero",value="0"),))).total_costs == 0
    assert compare((replace(BASE,costs=(GAMMA,replace(GAMMA,key="other"))),)).status == "error"


def test_effective_cost_and_nominal_base():
    c = replace(GAMMA,unit="effective",value="0.1")
    assert cents(simulate(replace(BASE,initial="1000",rate="0",costs=(c,))).total.closing) == 900
    c = replace(GAMMA,start=2,end=2)
    assert simulate(replace(BASE,costs=(c,))).total.internal == D("0.10")


def test_scheduled_extra_and_trade():
    c = Cost("Z","entry","extra","rate","0.1")
    t = Cost("T","trade","budget","rate","0.1")
    event = Payment("Z",2,"100","early","Beleg")
    r = simulate(replace(BASE,costs=(c,t),extras=(event,),rate="0"))
    assert r.total.closing == 81 and r.total.internal == 19
    assert r.outflows[1] == 100
    assert compare((replace(BASE,extras=(event,event)),)).status == "error"
    assert compare((replace(BASE,extras=(event,),duration=1),)).status == "error"


def test_first_shortfall_and_phase():
    c = Cost("charge","piece","fixed","once","220",start=2)
    r = compare((replace(BASE,costs=(c,)),))
    assert r.status == "error"
    assert r.notices[0].value == 20 and r.notices[0].field == "charge"
    assert "Monat 2" in r.notices[0].effect


@pytest.mark.parametrize("change",[
    dict(months=0),dict(months=1201),dict(months=True),dict(duration=13),dict(interval=2),
    dict(market="-1"),dict(market="NaN"),dict(market="Infinity"),dict(market=0.1),
    dict(inflation="-1.01"),dict(rate="-1"),dict(rate="100000000.01"),dict(rate="1.001"),
    dict(rate="1e99999"),dict(rate="9"*10000),dict(dynamic="-0.5"),dict(timing="x"),
    dict(transfer="5"),dict(guarantee="1.1"),dict(initial="nan"),dict(existing=True),
    dict(costs=(GAMMA,)*65),dict(extras=(None,)*2401),dict(rate=None),dict(market=None)
])
def test_invalid_or_missing(change):
    assert compare((replace(BASE,**change),)).status in ("error","incomplete")


def test_limits_rounding_and_nonpositive_reference():
    assert cents(D("1.005")) == D("1.01") and cents(D("-1.005")) == D("-1.01")
    assert difference(D("-10"),D("10")) == (20,None)
    assert difference(D("0"),D("1")) == (1,None)
    assert number("100000000","amount",money=True) == 100000000
    assert simulate(replace(BASE,months=1200)).total.closing == 120000
    assert compare(tuple(replace(BASE,name=str(i)) for i in range(5))).status == "ok"
    for scenarios in [(), (BASE,)*6]:
        with pytest.raises(Invalid):
            compare(scenarios)


def test_no_yield_before_confirmation(monkeypatch):
    import backend.retirement.simulation as simulation
    pair = (BASE, replace(BASE, name="B", market="0.05"))
    with monkeypatch.context() as m:
        m.setattr(simulation, "effective_yield", lambda _: pytest.fail("Vorzeitige Renditeberechnung"))
        preview = compare(pair)
        assert preview.status == "confirmation_required" and not preview.differences
    assert compare(pair, preview.confirm("Rendite bewusst geändert")).status == "ok"


def test_decimal_context_does_not_change_results():
    s = replace(BASE, market="0.04321", inflation="0.022", costs=(GAMMA,))
    reference = simulate(s)
    with localcontext() as context:
        context.prec = 5
        context.rounding = ROUND_DOWN
        assert simulate(s) == reference
        assert context.prec == 5 and context.rounding == ROUND_DOWN


def test_existing_needs_explicit_dates():
    plan = (Payment("i", 2, "120", "early", "Beleg"),)
    s = replace(BASE, existing=True, duration=12, schedule=plan, rate="0", source="Test")
    assert compare((s,)).status == "incomplete"
    r = simulate(replace(s, first_increase=6))
    assert r.outflows[1] == 120 and sum(r.outflows) == 120


def test_fractional_asset_allocation_and_no_float():
    fund = Cost("F", "fund", "fund_assets", "monthly", "0.001")
    s = replace(BASE, months=1, initial="1000", fund_share="0.5", costs=(fund,))
    assert simulate(s).total.internal == D("0.5")
    assert compare((replace(s, costs=(replace(fund, value=0.1),)),)).status == "error"


def test_first_year_delay_and_cent_dynamics():
    s = replace(BASE, months=8, rate="10.05", dynamic="0.1", first_increase=7)
    r = simulate(s)
    assert [m.paid for m in r.months] == [D("10.05")]*6 + [D("11.06")]*2


def test_underfunded_trade_reports_specific_rule():
    fee = Cost("order", "trade", "budget", "eur", "101")
    n = compare((replace(BASE, costs=(fee,)),)).notices[0]
    assert n.level == "error" and n.field == "order" and n.value == 1


def test_payment_clock_and_compound_boundaries():
    s = replace(BASE, extras=(Payment("Z", 2, "3", "early", "Test"),))
    r = simulate(s)
    assert r.flows[1] == -103 and len(r.flows) == 13
    assert r.total.closing == 1203 and r.customer_gain == 0
    assert sum(r.flows) == 0


def test_nonzero_return_on_long_plan():
    r = simulate(replace(BASE, months=1200, market="0.05"))
    assert len(r.years) == 100
    assert r.irr.status == "ok" and abs(r.irr.annual - D("0.05")) < D("1e-12")
    assert r.irr.residual < D("0.005") and r.irr.width < D("1e-12")


def test_documented_cent_booking_only():
    s = replace(BASE, months=1, initial="5", rate="0", costs=(GAMMA,))
    assert simulate(s).total.internal == D("0.005")
    rounded = replace(GAMMA, book_cents=True)
    assert compare((replace(s, costs=(rounded,)),)).status == "incomplete"
    assert simulate(replace(s, costs=(replace(rounded, source="Beleg"),))).total.internal == D("0.01")
    beta = Cost("B", "beta", "regular", "rate", "0.001", book_cents=True, source="Beleg")
    assert simulate(replace(s, rate="5", costs=(beta,))).total.internal == D("0.01")


def test_limit_is_per_input_not_future_balance():
    s = replace(BASE, months=13, rate="100000000", dynamic="0.05")
    assert simulate(s).months[-1].paid == 105000000


def test_same_instalment_different_financing_costs():
    loan = Financing("10", (Instalment(1, "10", "1"),))
    a = replace(BASE, financing=loan)
    b = replace(a, name="B", financing=Financing("9", (Instalment(1, "9", "2"),)))
    assert "financing" in {n.field for n in compare((a,b)).notices}


def test_deflation_and_after_contributions():
    s = replace(BASE, rate="0", duration=0, initial="900", inflation="-0.1")
    assert cents(simulate(s).real_capital) == 1000
