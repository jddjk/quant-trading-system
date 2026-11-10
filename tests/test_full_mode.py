"""Full-account mode and smart execution against a fake broker with order-book, limits, partial fills."""
import pytest

from qts.brokers import live
from qts.brokers.execution import ExecConfig, smart_execute


class SmartFake:
    name, live, supports_fractional = "fake", True, True

    def __init__(self, held=None, cash=10_000.0, fill_plan=None, price=100.0):
        self.held, self.cash, self.price = dict(held or {}), cash, price
        self.fill_plan = fill_plan or {}          # ticker -> list of fill fractions per attempt
        self.orders, self.log = {}, []

    # account
    def positions(self):
        return {t: q for t, q in self.held.items() if q > 1e-9}

    def buying_power_usd(self):
        return self.cash

    def account(self):
        return dict(equity=self.cash + sum(q * self.price for q in self.held.values()), cash=self.cash)

    def prices(self, syms):
        return {s: self.price for s in syms}

    def instrument_meta(self, syms):
        return {s: {"securityType": "STOCK", "isCommonShare": True, "status": "ACTIVE", "leverageFactor": None}
                for s in syms}

    def warnings(self, s):
        return []

    def quote(self, t):
        return {"bid": self.price - 0.05, "ask": self.price + 0.05, "last": self.price}

    # orders
    def _fill(self, oid, frac):
        o = self.orders[oid]
        q = min(o["qty"], o["filled"] + frac * o["qty"]) - o["filled"]
        if q > 0:
            sgn = 1 if o["side"] == "buy" else -1
            self.held[o["t"]] = self.held.get(o["t"], 0) + sgn * q
            self.cash -= sgn * q * o["px"]
            o["filled"] += q
            o["amount"] += q * o["px"]

    def place_limit(self, t, side, qty, px, cid):
        oid = f"o{len(self.orders)}"
        self.orders[oid] = dict(t=t, side=side, qty=qty, px=px, filled=0.0, amount=0.0, attempt=0, open=True)
        self.log.append(("limit", t, side, qty, round(px, 4)))
        self._step(oid)
        return oid

    def _step(self, oid):
        o = self.orders[oid]
        plan = self.fill_plan.get(o["t"], [1.0])
        frac = plan[o["attempt"]] if o["attempt"] < len(plan) else 0.0
        self._fill(oid, frac)
        o["attempt"] += 1

    def modify_price(self, oid, px):
        self.orders[oid]["px"] = px
        self.log.append(("modify", self.orders[oid]["t"], round(px, 4)))
        self._step(oid)
        return oid

    def cancel(self, oid):
        self.orders[oid]["open"] = False
        self.log.append(("cancel", self.orders[oid]["t"]))

    def order(self, oid):
        o = self.orders[oid]
        st = "FILLED" if o["filled"] >= o["qty"] - 1e-9 else ("CANCELED" if not o["open"] else "PARTIAL_FILLED")
        return {"status": st, "execution": {"filledQuantity": str(o["filled"]), "filledAmount": str(o["amount"])}}

    def place_amount_buy(self, t, amount, cid):
        oid = self.place_limit(t, "buy", amount / self.price, self.price, cid)
        return oid

    def place_market_sell(self, t, qty, cid):
        return self.place_limit(t, "sell", qty, self.price, cid)


NOSLEEP = lambda s: None
CFG = ExecConfig(wait_s=10, poll_s=10)


def test_limit_chase_partial_then_cancel():
    br = SmartFake(fill_plan={"AAA": [0.5, 0.0, 0.0]})
    f = smart_execute(br, "AAA", 10, 100.0, CFG, NOSLEEP)
    assert f.filled_qty == pytest.approx(5) and f.status == "partial"
    kinds = [x[0] for x in br.log]
    assert kinds[0] == "limit" and kinds.count("modify") >= 1 and kinds[-1] == "cancel"
    prices = [x[-1] for x in br.log if x[0] in ("limit", "modify")]
    assert prices == sorted(prices) and max(prices) <= 100.0 * 1.015 + 1e-9      # escalates, never past the cap


def test_fraction_and_slippage_record():
    br = SmartFake()
    f = smart_execute(br, "BBB", 3.4, 100.0, CFG, NOSLEEP)
    assert f.filled_qty == pytest.approx(3.4, rel=1e-3) and f.status == "filled"
    assert f.slippage_bps is not None and 0 <= f.slippage_bps < 150


@pytest.fixture(autouse=True)
def iso(tmp_path, monkeypatch):
    monkeypatch.setattr(live, "STATE_DIR", tmp_path / "state")
    monkeypatch.setattr(live, "LOG_DIR", tmp_path / "log")
    monkeypatch.setattr(live, "ROOT", tmp_path)
    monkeypatch.setattr(live, "last_prices", lambda syms: {s: 100.0 for s in syms})
    monkeypatch.setattr(live, "MAX_ORDER_FRAC", 1.0)
    return tmp_path


def targets(d, decided="2026-11-09"):
    return lambda s: {"targets": d, "decided": decided, "last_processed": decided, "reason": "scheduled"}


ok = lambda: (True, "t")


def arm_full(br, exclude=()):
    live.arm("fake", "s", None, "kr_retail_basic", "2099-01-01", confirm=lambda _: "s FULL", mode="full",
             reserve_pct=0.02, exclude=list(exclude), broker=br)


def test_full_mode_adopts_and_sells_unwanted(monkeypatch):
    br = SmartFake(held={"TSLA": 20, "AAPL": 10, "KEEP": 5}, cash=1000.0)    # NAV = 3,500 managed + 1,000 cash
    arm_full(br, exclude=["KEEP"])
    monkeypatch.setattr(live, "load_targets", targets({"AAPL": 0.5, "MSFT": 0.4, "SHY": 0.1}))
    live.sync("fake", "s", execute=True, broker=br, now_ok=ok, sleeper=NOSLEEP)
    assert br.held.get("TSLA", 0) == pytest.approx(0)        # sold: not wanted
    assert br.held["KEEP"] == 5                              # excluded: untouched
    assert br.held.get("MSFT", 0) > 0                        # bought
    nav = 1000 + 3000                                        # TSLA+AAPL value + cash (KEEP excluded)
    assert br.cash >= nav * 0.10 - 1                         # SHY weight kept as cash (policy) + 2% reserve
    assert br.cash > 0                                       # never negative: no margin


def test_full_mode_invests_deposit_between_decisions(monkeypatch):
    br = SmartFake(held={}, cash=10_000.0)
    arm_full(br)
    monkeypatch.setattr(live, "load_targets", targets({"AMD": 0.5, "NVDA": 0.5}))
    live.sync("fake", "s", execute=True, broker=br, now_ok=ok, sleeper=NOSLEEP)
    invested = sum(q * 100 for q in br.held.values())
    assert invested == pytest.approx(9800, rel=0.01)
    br.cash += 5_000                                          # deposit; no new decision (paper pending cleared)
    monkeypatch.setattr(live, "load_targets", lambda s: {"targets": None, "decided": None,
                                                         "last_processed": "2026-11-10", "reason": ""})
    live.sync("fake", "s", execute=True, broker=br, now_ok=ok, sleeper=NOSLEEP)
    invested2 = sum(q * 100 for q in br.held.values())
    assert invested2 == pytest.approx(14_700, rel=0.02)       # deposit invested into the same targets


def test_full_mode_raises_cash_on_deficit(monkeypatch):
    br = SmartFake(held={}, cash=10_000.0)
    arm_full(br)
    monkeypatch.setattr(live, "load_targets", targets({"AMD": 0.5, "NVDA": 0.5}))
    live.sync("fake", "s", execute=True, broker=br, now_ok=ok, sleeper=NOSLEEP)
    br.cash -= 2_000                                          # e.g. a withdrawal left cash negative
    monkeypatch.setattr(live, "load_targets", lambda s: {"targets": None, "decided": None,
                                                         "last_processed": "2026-11-10", "reason": ""})
    live.sync("fake", "s", execute=True, broker=br, now_ok=ok, sleeper=NOSLEEP)
    assert br.cash >= 0


def test_first_start_uses_preview_between_decisions(monkeypatch, iso):
    import pandas as pd
    br = SmartFake(held={}, cash=10_000.0)
    arm_full(br)
    monkeypatch.setattr(live, "load_targets", lambda s: {"targets": None, "decided": None,
                                                         "last_processed": "2026-11-10", "reason": ""})
    d = iso / "previews" / "s"
    d.mkdir(parents=True)
    pd.DataFrame({"ticker": ["AMD", "NVDA", "INTC"], "as_of_close": "2026-11-10",
                  "would_hold_weight": [0.5, 0.5, 0.0]}).to_csv(d / "latest.csv", index=False)
    live.sync("fake", "s", execute=True, broker=br, now_ok=ok, sleeper=NOSLEEP)
    assert set(br.held) == {"AMD", "NVDA"}
    assert live.load_state("fake", "s")["last_targets"] == {"AMD": 0.5, "NVDA": 0.5}
