"""Unabhängige Sollwerte aus berichte/008.2a/Referenzfaelle.md und Arturs Ergänzungen."""
from dataclasses import replace
from decimal import Decimal as D
import pytest

from backend.retirement.inputs import Cost, Scenario, Financing, Instalment, Payment, cents
from backend.retirement.metrics import effective_yield, customer_flows
from backend.retirement.simulation import simulate
from backend.retirement.comparison import compare
from backend.retirement.costs import Shortfall

MONTHLY = "0.126825030131969720661201"
BASE = Scenario("A", 12, "0", ())


def run(*costs, **options):
    return simulate(replace(BASE, costs=costs, **options))


def notice(preview, field):
    return next(n for n in preview.notices if n.field == field)


def check_yield(result, percent):
    assert result.status == "ok"
    assert (result.annual * 100).quantize(D("0.0001")) == D(percent)
    assert result.residual < D("0.005") and result.width < D("1e-12")


def test_R01_confirm_and_change():
    a = replace(BASE, months=360, rate="100")
    b = replace(a, name="B", rate="125")
    pre = compare((a,b))
    assert pre.status == "confirmation_required" and not pre.results
    assert notice(pre, "rate").delta == 25
    assert notice(pre, "paid").delta == 9000
    assert notice(pre, "paid").percent == 25
    approval = pre.confirm("Unterschiedliche Budgets beabsichtigt")
    done = compare((a,b), approval)
    assert done.status == "ok"
    assert [r.total.closing for r in done.results] == [36000,45000]
    assert all(r.customer_gain == r.irr.annual == 0 for r in done.results)
    assert compare((a,replace(b,rate="126")), approval).status == "confirmation_required"


def test_R02_compound():
    r = run(lump="1000", market="0.05", months=24)
    assert [cents(y.closing) for y in r.years] == [1050, D("1102.50")]
    check_yield(r.irr, "5.0000")


def test_R03_loss():
    r = run(lump="1000", market="-0.1", months=24)
    assert cents(r.total.closing) == 810
    assert cents(r.customer_gain) == -190
    check_yield(r.irr, "-10.0000")


def test_R04_annuity():
    for timing, expected in (("early","1280.93"), ("late","1268.25")):
        r = run(rate="100", market=MONTHLY, timing=timing)
        assert cents(r.total.closing) == D(expected)
        check_yield(r.irr, "12.6825")


def test_R05_dynamic():
    r = run(rate="100", months=36, dynamic="0.05")
    assert r.total.paid == 3783
    assert [m.paid for m in r.months[11:13]] == [100,105]


def test_R06_intervals_and_same_boundary():
    for h, amount in ((1,"100"), (3,"300"), (6,"600"), (12,"1200")):
        r = run(interval=h, rate=amount)
        assert r.total.paid == r.total.closing == 1200
    assert r.irr.status == "indeterminate" and r.irr.annual is None
    assert r.flows == (0,) * 13
    quarter = run(interval=3, rate="300", market=MONTHLY)
    assert cents(quarter.total.closing) == D("1255.65")


def test_R07_extra_after_regular():
    extra = Payment("Z",18,"250","late","Testbeleg")
    r = run(rate="100", months=24, duration=12, extras=(extra,), allow_late_extras=True)
    assert r.total.closing == 1450
    assert [m.paid for m in r.months[12:]] == [0]*5 + [250] + [0]*6


def test_R08_capped_alpha():
    alpha = Cost("A","alpha","static","rate","0.025",cap=24,spread=12)
    r = run(alpha, rate="100", months=60)
    assert r.total.internal == 60 and r.total.closing == 5940
    assert [m.internal for m in r.months] == [5]*12+[0]*48


def test_R09_cent_remainder_and_shortfall():
    alpha = Cost("A","alpha","amount","eur","10",spread=3)
    r = run(alpha, months=3, duration=3, rate="100")
    assert [m.internal for m in r.months] == [D("3.34"), D("3.33"), D("3.33")]
    assert r.total.closing == 290
    with pytest.raises(Shortfall) as e:
        run(replace(alpha,spread=0), months=3, duration=3, rate="100")
    assert (e.value.month, e.value.rule, e.value.missing) == (1,"A",10)


def test_R10_gamma():
    r = run(Cost("G","gamma","after_growth","nominal","0.012"), initial="1000")
    assert cents(r.total.closing) == D("988.07")
    assert cents(r.total.internal) == D("11.93")


def test_R11_beta():
    r = run(Cost("B","beta","regular","rate","0.02"),
            Cost("E","entry","lump","rate","0.01"), months=1, rate="100",lump="200")
    assert r.total.closing == 296
    assert sorted(r.total.costs.values()) == [2,2]


def test_R12_load():
    load = Cost("A","load","nav","rate","0.05")
    other = replace(load,key="B",basis="budget")
    assert run(load,lump="105").total.closing == 100
    assert run(other,lump="105").total.closing == D("99.75")
    assert compare((replace(BASE,costs=(load,other)),)).status == "error"


def test_R13a_known_cashflows():
    flows = customer_flows(D(0),[D(1050)]+[D(0)]*12,D(1100))
    assert flows == (-1050,)+(0,)*11+(1100,)
    check_yield(effective_yield(flows),"4.7619")


def test_R13b_external_fee():
    fee = Cost("H","fee","fixed","once","50",location="external",timing="early")
    for market, final, gain, irr in [("0.1",1100,50,"4.7619"),("0",1000,-50,"-4.7619")]:
        r = run(fee,lump="1000",market=market)
        assert r.expense == 1050 and cents(r.total.closing) == final
        assert cents(r.customer_gain) == gain
        check_yield(r.irr,irr)


def test_R14_financing():
    loan = Financing("120",tuple(Instalment(m,"10","1") for m in range(1,13)))
    r = run(lump="1000",financing=loan)
    assert r.expense == 1132 and r.total.closing == 1000 and r.total_costs == 132
    assert r.total.costs["external","financing","principal"] == 120
    assert r.total.costs["external","financing","interest"] == 12
    assert r.flows == (-1000,)+(-11,)*11+(989,)
    check_yield(r.irr,"-12.4300")


def test_R15_real():
    r = run(lump="1000",market="0.05",months=24,inflation="0.02")
    assert cents(r.real_capital) == D("1059.69")
    assert cents(r.total.closing) == D("1102.50")


def test_R16_identity():
    a = replace(BASE, rate="100", market=MONTHLY)
    result = compare((a,replace(a,name="B")))
    assert result.status == "ok" and not result.notices
    assert result.results[0] == result.results[1]
    assert result.differences[0]["closing"] == (0,0)
    assert result.differences[0]["yield_points"] == 0


def test_R17_existing():
    plan = tuple(Payment(str(m),m,"100","late","Testplan") for m in range(1,13))
    r = run(initial="2000",lump="500",existing=True,source="Test",schedule=plan,
            duration=12,first_increase=13)
    assert r.total.paid == 1700 and r.economic_input == r.total.closing == 3700
    assert r.customer_gain == 0


def test_R18_fixed_and_external():
    r = run(Cost("T","trade","budget","eur","2"),
            Cost("P","piece","fixed","annual","12"),
            Cost("H","service","fixed","monthly_eur","3",location="external"),lump="1000")
    assert (r.total.closing,r.expense,r.total_costs,r.customer_gain) == (986,1036,50,-50)


def test_R19_same_base_no_sequential_charging():
    gamma = Cost("G","gamma","after_growth","monthly","0.001")
    fund = Cost("F","fund","fund_assets","monthly","0.001")
    for principal, amount, closing in [("1000",1,998),("100000",100,99800)]:
        r = run(gamma,fund,initial=principal,months=1)
        assert list(r.total.costs.values()) == [amount,amount]
        assert r.total.closing == closing
    net = replace(BASE,costs=(fund,),net_components=("fund",))
    assert compare((net,)).status == "error"


def test_R20_ambiguity():
    def irr(*values):
        return effective_yield(tuple(map(D,values)))
    multiple = irr(-100,230,-132)
    assert multiple.status == "multiple_roots" and multiple.annual is None
    assert multiple.roots == (D("0.10"),D("0.20"))
    repeated = irr(-100,200,-100)
    assert repeated.status == "repeated_root" and repeated.roots == (0,) and repeated.annual is None
    assert irr().status == irr(0,0).status == "indeterminate"
    assert irr(-1,-2).status == irr(1,2).status == "no_sign_change"
    assert irr(-100,200,-100,1).status == "unsupported_sign_changes"
    assert irr(-100,1,-100).status == "no_root"
