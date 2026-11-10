"""News watch: react to FRESH news between weekly decisions (opt-in; settings.json news_watch = true).

Every `news_watch_every_min` minutes (autopilot), for the account's holdings and the model's top candidates:
  1. fetch headlines; keep only articles not seen before (<= 36 h old), score them (qts.news);
  2. combine with the model: adjusted expected 20-day return
         mu_adj = mu_model + 0.15 * news_weight * sigma_20d * s_news
  3. trade only when the news changes the expected return by more than the round-trip cost
         |0.15 * news_weight * sigma_20d * s_news| > 2 * commission + 0.5%        (never trade just to trade)
  4. actions
     * bad news on a holding, mu_adj < 0      -> sell `news_cut` x news_weight (default 50%) of it
     * good news on a top-15 candidate not held, mu_adj > 0, spare cash -> buy up to `news_buy_weight` (3%)
       (cash only: it never sells other holdings to make room)
     * a holding jumped > 3 daily sigmas since the last close WITHOUT good news, and is now above its
       target weight -> trim back to target (take the unexplained jump as profit; it tends to fade)
     * good news on a holding: keep (no action; positive news drift)
  5. the change is remembered as an override until the next weekly decision, so the daily maintenance does
     not undo it.
Orders go out only in an allowed session (regular, or also day / pre / after market if armed with
--sessions extended, whole-share limits there). Not backtested: no point-in-time news archive exists.
"""
from __future__ import annotations

import math
import re
from datetime import date, datetime, timezone

import numpy as np

from .brokers import live as L
from .brokers.base import Order
from .fees import settings
from .news import fetch, score_articles

NEWS_K = 0.15
HOURS = 36


def _key(title: str) -> str:
    return re.sub(r"\W+", "", title.lower())[:80]


_REF: dict = {}


def _ref_close(names) -> dict:
    """Last regular close, cached per day (the stream path must not wait for a download each headline)."""
    today = str(date.today())
    miss = [t for t in names if (today, t) not in _REF]
    if miss:
        for t, v in L.last_regular_close(miss).items():
            _REF[(today, t)] = v
    return {t: _REF.get((today, t)) for t in names}


def watch(broker_name: str, strategy: str, broker=None, now_ok=None, sleeper=None, sources=None,
          prices=None, ref_close=None, only=None, wait_lock_s: float = 0.0) -> dict:
    """only: restrict to these tickers (the real-time stream passes the tickers a headline names)."""
    if not settings().get("news_watch"):
        return {"acted": [], "why": "news watch off"}
    with L._Lock(broker_name, wait_s=wait_lock_s):
        return _watch(broker_name, strategy, broker, now_ok, sleeper, sources, prices, ref_close, only)


def _watch(broker_name, strategy, broker, now_ok, sleeper, sources, prices, ref_close, only) -> dict:
    cfg = settings()
    if not cfg.get("news_watch"):
        return {"acted": [], "why": "news watch off"}
    st = L.load_state(broker_name, strategy)
    armed = st.get("armed") or {}
    if not armed:
        return {"acted": [], "why": "not armed"}
    if (L.ROOT / "KILL_SWITCH").exists():
        return {"acted": [], "why": "kill switch"}
    from .paper.lookup import ranking
    rk, src = ranking(strategy)
    if rk is None:
        return {"acted": [], "why": src}
    br = broker or L.make_broker(broker_name)
    mode = L._mode(st)
    held, managed, cash, excl = L._view(br, st, None, mode)
    top = [t for t in rk.sort_values("rank").index if t not in excl and t != "SHY"][:15]
    names = sorted((set(managed) | set(top)) - excl)
    if only is not None:
        names = [t for t in names if t in set(only)]
    if not names:
        return {"acted": [], "why": "not a holding or top candidate"}
    w_news = float(cfg.get("news_weight", 1.0))
    fee = float(cfg.get("commission_rate", 0.0025))
    gate = 2 * fee + 0.005
    now = datetime.now(timezone.utc)
    seen = st.setdefault("news_seen", {})
    events = {}
    for t in names:
        arts = [a for a in fetch(t, 2, sources)
                if (now - datetime.fromisoformat(a["time"])).total_seconds() <= HOURS * 3600
                and _key(a["title"]) not in set(seen.get(t, []))]
        if arts:
            s = score_articles(arts)
            events[t] = dict(score=float(np.mean(s)), n=len(arts), keys=[_key(a["title"]) for a in arts],
                             headline=max(zip(arts, s), key=lambda x: abs(x[1]))[0]["title"][:160])
    px = prices or (br.prices(names) if hasattr(br, "prices") else {})
    ref = ref_close or _ref_close(names)
    nav = cash + sum(q * (px.get(t) or 0) for t, q in managed.items())
    tg = dict(st.get("last_targets") or {})
    ov = st.setdefault("news_overrides", {})
    plans = []
    for t in names:
        ev = events.get(t)
        p = px.get(t)
        if not p or t not in rk.index or nav <= 0:
            continue
        r = rk.loc[t]
        sig = float(r.get("sigma_h", 0.1) or 0.1)
        mu = float(r["mu"])
        s_new = ev["score"] if ev and abs(ev["score"]) >= float(cfg.get("news_min_score", 0.5)) else 0.0
        delta = NEWS_K * w_news * sig * s_new
        w_now = managed.get(t, 0.0) * p / nav
        target = float(ov.get(t, {}).get("target", tg.get(t, 0.0)))
        if s_new < 0 and t in managed and mu + delta < 0 and abs(delta) > gate:
            cut = min(1.0, float(cfg.get("news_cut", 0.5)) * w_news)
            plans.append((t, -managed[t] * cut, p, f"bad news {s_new:+.2f}: {ev['headline']}", w_now * (1 - cut)))
        elif s_new > 0 and t not in managed and t in top and mu + delta > 0 and delta > gate:
            spare = cash - nav * float(armed.get("reserve_pct", 0.02))
            buy_w = min(float(cfg.get("news_buy_weight", 0.03)) * min(w_news, 2.0), max(spare, 0) / nav)
            if buy_w * nav >= max(L.MIN_ORDER_USD, L.MAINT_MIN_FRAC * nav):
                plans.append((t, buy_w * nav / p, p, f"good news {s_new:+.2f}: {ev['headline']}", buy_w))
        elif t in managed and s_new <= 0:
            rc = ref.get(t)
            jump = (p / rc - 1) if rc else 0.0
            sd = sig / math.sqrt(20)
            if jump > 3 * sd and w_now > target + 0.005:
                excess = (w_now - target) * nav / p
                if excess * p * jump > fee * excess * p * 2:          # the realised jump covers the fees
                    plans.append((t, -excess, p, f"unexplained jump {jump:+.1%} (no good news): take profit",
                                  target))
    for t, ev in events.items():                                    # mark as seen once evaluated
        seen[t] = (seen.get(t, []) + ev["keys"])[-60:]
    if not plans:
        L.save_state(broker_name, strategy, st)
        return {"acted": [], "events": {t: {k: v for k, v in e.items() if k != "keys"} for t, e in events.items()}}
    allow_ext = armed.get("sessions", "regular") == "extended"
    if now_ok:
        ok, why = now_ok()
        session = "regular" if ok else None
    else:
        session, why = L.current_session(br, allow_ext, edges_ok=True)
    if session is None:
        for t, ev in events.items():                                # not tradable now: re-evaluate next window
            seen[t] = [k for k in seen[t] if k not in set(ev["keys"])]
        L.save_state(broker_name, strategy, st)
        return {"acted": [], "why": f"news to act on, but no trading window now ({why})",
                "pending": [p[0] for p in plans]}
    frac_ok = session == "regular" and getattr(br, "supports_fractional", False)
    orders = []
    for t, q, p, why_t, new_w in plans:
        q = q if frac_ok else (math.floor(q) if q > 0 else -math.floor(-q))
        if q and abs(q) * p >= L.MIN_ORDER_USD:
            orders.append(Order(t, q, p, "news: " + why_t[:120]))
            ov[t] = {"target": round(new_w, 5), "since": str(date.today()), "why": why_t[:160],
                     "decision": st.get("last_decision")}
    L._execute(br, [o for o in orders if o.qty < 0], st, broker_name, strategy, mode, sleeper=sleeper,
               session=session)
    L._execute(br, [o for o in orders if o.qty > 0], st, broker_name, strategy, mode, sleeper=sleeper,
               session=session)
    L.save_state(broker_name, strategy, st)
    L.log(dict(action="news_watch", strategy=strategy, session=session, orders=[o.__dict__ for o in orders]))
    return {"acted": [o.__dict__ for o in orders], "session": session}
