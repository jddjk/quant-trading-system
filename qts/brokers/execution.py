"""Order execution with real-world frictions: slippage limits, unfilled / partial orders, fractional remainders.

For a broker that supports it (Toss: place_limit / modify_price / cancel / place_amount_buy / place_market_sell /
quote / order):

  1. whole shares as a marketable LIMIT order:
       buy  limit = min(ask * (1 + step), reference * (1 + max_slippage))
       sell limit = max(bid * (1 - step), reference * (1 - max_slippage))
  2. wait up to `wait_s` for fills (polling); if not fully filled, re-price the remainder one step more
     aggressively (price-only modify, as the Toss spec allows for US orders), up to len(steps) attempts,
     never beyond the max-slippage cap
  3. anything still open is cancelled; the shortfall is retried by the next daily run
  4. fractional remainder (worth >= min_fraction_usd): amount-based market buy / fractional market sell,
     only if the bid-ask spread is tight (<= max_spread)
Each fill records reference price, arrival mid-price, average fill price and slippage in basis points.

Brokers without these methods fall back to their plain `submit()`.
"""
from __future__ import annotations

import math
import time
import uuid
from dataclasses import dataclass, field


@dataclass
class ExecConfig:
    max_slippage: float = 0.015          # never pay more than reference*(1+1.5%) / sell below reference*(1-1.5%)
    steps: tuple = (0.002, 0.005, 0.010)  # limit offsets from the touch, per attempt
    wait_s: int = 120
    poll_s: int = 10
    min_fraction_usd: float = 10.0
    max_spread: float = 0.005
    allow_fraction: bool = True           # False outside the regular session (Toss: fractional = regular hours only)
    max_limit_spread: float = 0.02        # skip whole-share limit orders when the book is wider than this


@dataclass
class Fill:
    ticker: str
    side: str
    requested: float
    filled_qty: float = 0.0
    filled_amount: float = 0.0
    reference: float = 0.0
    arrival_mid: float | None = None
    commission: float = 0.0
    tax: float = 0.0
    status: str = "pending"
    notes: list = field(default_factory=list)

    @property
    def avg_price(self) -> float | None:
        return self.filled_amount / self.filled_qty if self.filled_qty > 0 else None

    @property
    def slippage_bps(self) -> float | None:
        """Positive = cost. Measured against the arrival mid price (or the reference if unknown)."""
        base = self.arrival_mid or self.reference
        if not self.avg_price or not base:
            return None
        sgn = 1 if self.side == "buy" else -1
        return sgn * (self.avg_price / base - 1) * 1e4

    def to_dict(self):
        d = {k: v for k, v in self.__dict__.items()}
        d.update(avg_price=self.avg_price, slippage_bps=self.slippage_bps)
        return d


def _cid(ticker, side, tag) -> str:
    return f"qts{time.strftime('%m%d%H%M')}{ticker}{side[0]}{tag}{uuid.uuid4().hex[:4]}".replace(".", "")[:36]


def _wait(br, oid, cfg, sleeper) -> dict:
    deadline = cfg.wait_s
    d = {}
    while deadline > 0:
        d = br.order(oid) or {}
        if d.get("status") in ("FILLED", "CANCELED", "REJECTED", "REPLACED"):
            return d
        sleeper(cfg.poll_s)
        deadline -= cfg.poll_s
    return br.order(oid) or d


def _filled(d) -> tuple[float, float]:
    ex = d.get("execution") or {}
    q = float(ex.get("filledQuantity") or 0)
    a = float(ex.get("filledAmount") or 0) or q * float(ex.get("averageFilledPrice") or 0)
    return q, a


def _fees(d) -> tuple[float, float]:
    ex = d.get("execution") or {}
    return float(ex.get("commission") or 0), float(ex.get("tax") or 0)


def smart_execute(br, ticker: str, qty: float, reference: float, cfg: ExecConfig = ExecConfig(),
                  sleeper=time.sleep) -> Fill:
    """qty > 0 buy, qty < 0 sell (shares, may be fractional)."""
    side = "buy" if qty > 0 else "sell"
    f = Fill(ticker, side, abs(qty), reference=reference)
    q = br.quote(ticker)
    bid, ask = q.get("bid"), q.get("ask")
    if bid and ask:
        f.arrival_mid = (bid + ask) / 2
    touch = (ask if side == "buy" else bid) or q.get("last") or reference
    whole = math.floor(abs(qty) + 1e-9)
    if whole >= 1 and bid and ask and (ask - bid) / ((ask + bid) / 2) > cfg.max_limit_spread:
        f.notes.append(f"skipped: spread {(ask - bid) / ((ask + bid) / 2):.1%} too wide")
        whole = 0
        qty = 0.0
    if whole >= 1:
        cap = reference * (1 + cfg.max_slippage) if side == "buy" else reference * (1 - cfg.max_slippage)
        oid, got_q, got_a = None, 0.0, 0.0
        for i, step in enumerate(cfg.steps):
            px = touch * (1 + step) if side == "buy" else touch * (1 - step)
            px = min(px, cap) if side == "buy" else max(px, cap)
            try:
                if oid is None:
                    oid = br.place_limit(ticker, side, whole, px, _cid(ticker, side, "L"))
                else:
                    oid = br.modify_price(oid, px) or oid
            except Exception as e:
                f.notes.append(f"attempt {i + 1}: {e}")
                break
            d = _wait(br, oid, cfg, sleeper)
            got_q, got_a = _filled(d)
            if d.get("status") == "FILLED" or got_q >= whole - 1e-9:
                break
            if d.get("status") in ("CANCELED", "REJECTED"):
                f.notes.append(f"limit order {d.get('status').lower()}")
                oid = None
                break
            q = br.quote(ticker)
            touch = (q.get("ask") if side == "buy" else q.get("bid")) or touch
            if (side == "buy" and px >= cap - 1e-9) or (side == "sell" and px <= cap + 1e-9):
                f.notes.append("price cap reached")
                break
        if oid is not None and got_q < whole - 1e-9:
            try:
                br.cancel(oid)
                d = br.order(oid) or {}
                got_q, got_a = max(got_q, _filled(d)[0]), max(got_a, _filled(d)[1])
            except Exception as e:
                f.notes.append(f"cancel: {e}")
            f.notes.append(f"unfilled {whole - got_q:g} shares (retried next run)")
        f.filled_qty += got_q
        f.filled_amount += got_a
        if oid is not None:
            try:
                c, t = _fees(br.order(oid) or {})
                f.commission, f.tax = f.commission + c, f.tax + t
            except Exception:
                pass
    frac = abs(qty) - whole
    if frac > 1e-6 and not cfg.allow_fraction:
        f.notes.append(f"fraction {frac:.4f} left for the regular session")
        frac = 0.0
    if frac > 1e-6:
        q = br.quote(ticker)
        bid, ask = q.get("bid"), q.get("ask")
        px = (ask if side == "buy" else bid) or q.get("last") or reference
        spread_ok = bool(bid and ask and (ask - bid) / ((ask + bid) / 2) <= cfg.max_spread)
        if frac * px < cfg.min_fraction_usd:
            pass
        elif not spread_ok:
            f.notes.append("fraction skipped: spread too wide")
        elif abs(px / reference - 1) > cfg.max_slippage:
            f.notes.append("fraction skipped: price beyond slippage cap")
        else:
            try:
                oid = (br.place_amount_buy(ticker, frac * px, _cid(ticker, side, "F")) if side == "buy"
                       else br.place_market_sell(ticker, frac, _cid(ticker, side, "F")))
                d = _wait(br, oid, cfg, sleeper)
                fq, fa = _filled(d)
                f.filled_qty += fq
                f.filled_amount += fa
                c, t = _fees(d)
                f.commission, f.tax = f.commission + c, f.tax + t
            except Exception as e:
                f.notes.append(f"fraction: {e}")
    f.status = "filled" if f.filled_qty >= f.requested - 1e-6 else ("partial" if f.filled_qty > 0 else "unfilled")
    return f


def can_smart(br) -> bool:
    return all(hasattr(br, m) for m in ("quote", "place_limit", "modify_price", "cancel", "order",
                                        "place_amount_buy", "place_market_sell"))
