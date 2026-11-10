"""Real-time news: Alpaca's news WebSocket (Benzinga headlines, pushed within seconds of publication).

    qts broker news-stream            (the autopilot starts it automatically when the stream is enabled)

Needs a free Alpaca account's API key (market data only; nothing is traded at Alpaca):
    APCA_API_KEY_ID, APCA_API_SECRET_KEY   (environment variables, like the Toss keys)

Flow per headline:  push -> keep if it names a holding or a top-15 candidate -> score (qts.news, ms) ->
    qts.newswatch.watch(only=[ticker], article supplied) -> same fee gate / session rules / overrides as the
    15-minute watch -> orders via Toss.
Latency: Benzinga publishes seconds after a release; the push adds well under a second; scoring is milliseconds;
the Toss order path (internet + broker) adds roughly 0.2-2 s. End to end: typically a few seconds.
The connection is kept open with automatic reconnects; every headline's receive delay is logged
(<data>/logs/newsstream.jsonl) so the actual latency is visible in the dashboard.
"""
from __future__ import annotations

import json
import os
import time
from datetime import datetime, timezone

from .config import ROOT

URL = "wss://stream.data.alpaca.markets/v1beta1/news"
LOG = lambda: ROOT / "logs" / "newsstream.jsonl"       # noqa: E731
STATUS = lambda: ROOT / "logs" / "newsstream_status.json"   # noqa: E731


def keys() -> tuple[str | None, str | None]:
    return os.environ.get("APCA_API_KEY_ID"), os.environ.get("APCA_API_SECRET_KEY")


def parse(msg) -> list[dict]:
    """Alpaca stream frame (JSON array) -> news items [{id, title, summary, time, symbols, source, url}]."""
    data = json.loads(msg) if isinstance(msg, (str, bytes)) else msg
    out = []
    for m in data if isinstance(data, list) else [data]:
        if m.get("T") != "n":
            continue
        out.append(dict(id=m.get("id"), title=m.get("headline") or "", summary=m.get("summary") or "",
                        time=m.get("created_at") or m.get("updated_at") or datetime.now(timezone.utc).isoformat(),
                        symbols=[s.replace(".", "-") for s in m.get("symbols") or []],
                        source=m.get("source") or "benzinga", url=m.get("url") or ""))
    return out


def _write(path, obj, append=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a" if append else "w") as f:
        f.write(json.dumps(obj, default=str) + ("\n" if append else ""))


class Handler:
    """Filters, scores and reacts to streamed items. `react` is newswatch.watch (injected for tests)."""

    def __init__(self, broker_name: str, strategy_fn, react=None, watched_fn=None, refresh_s: int = 300):
        self.broker_name, self.strategy_fn = broker_name, strategy_fn
        if react is None:
            from .newswatch import watch as react
        self.react = react
        self.watched_fn = watched_fn or self._watched
        self.refresh_s, self._watched_at, self._set = refresh_s, 0.0, set()
        self.seen: set = set()

    def _watched(self) -> set:
        """Holdings (system state) + top-15 candidates of the armed strategy."""
        from .brokers import live as L
        from .paper.lookup import ranking
        strat = self.strategy_fn()
        st = L.load_state(self.broker_name, strat)
        out = set(st.get("positions", {})) | set((st.get("last_targets") or {}))
        rk, _ = ranking(strat)
        if rk is not None:
            out |= set(rk.sort_values("rank").index[:15])
        try:
            out |= set(L.make_broker(self.broker_name).positions())
        except Exception:
            pass
        return out - {"SHY"}

    def watched(self) -> set:
        if time.time() - self._watched_at > self.refresh_s:
            try:
                self._set, self._watched_at = self.watched_fn(), time.time()
            except Exception as e:
                print(f"[news-stream] watch list refresh failed: {e}")
        return self._set

    def on_items(self, items: list[dict]) -> list[dict]:
        acted = []
        now = datetime.now(timezone.utc)
        for it in items:
            if it["id"] in self.seen:
                continue
            self.seen.add(it["id"])
            try:
                lag = (now - datetime.fromisoformat(it["time"].replace("Z", "+00:00"))).total_seconds()
            except Exception:
                lag = None
            hits = sorted(set(it["symbols"]) & self.watched())
            _write(LOG(), dict(at=now.isoformat(), lag_s=lag, title=it["title"][:200], symbols=it["symbols"],
                               relevant=hits), append=True)
            if not hits:
                continue
            art = dict(title=it["title"], summary=it["summary"], time=it["time"], source=it["source"])
            t0 = time.time()
            try:
                r = self.react(self.broker_name, self.strategy_fn(), only=hits,
                               sources=[("stream", lambda t, d, a=art: [a])], wait_lock_s=300)
            except SystemExit as e:
                r = {"acted": [], "why": str(e)}
            except Exception as e:
                r = {"acted": [], "why": f"error: {e}"}
            r["reaction_s"] = round(time.time() - t0, 2)
            r["news_lag_s"] = lag
            print(f"[news-stream] {', '.join(hits)}: {it['title'][:90]} (news lag {lag if lag is None else round(lag, 1)}s)"
                  f" -> {'; '.join(o['reason'] for o in r.get('acted', [])) or r.get('why') or 'no action'}")
            acted.append(dict(r, symbols=hits, title=it["title"]))
        return acted


def run(broker_name: str, strategy_fn, connect=None, max_messages: int | None = None, handler: Handler | None = None):
    """Keep a connection open (reconnect with back-off). `connect` is injectable for tests."""
    key, secret = keys()
    if not key or not secret:
        raise SystemExit("set APCA_API_KEY_ID and APCA_API_SECRET_KEY (free Alpaca account; docs/TOSS_SETUP.md)")
    if connect is None:
        from websockets.sync.client import connect
    h = handler or Handler(broker_name, strategy_fn)
    n, backoff = 0, 1
    while True:
        try:
            with connect(URL, open_timeout=15) as ws:
                ws.send(json.dumps({"action": "auth", "key": key, "secret": secret}))
                ws.send(json.dumps({"action": "subscribe", "news": ["*"]}))
                _write(STATUS(), dict(state="connected", since=datetime.now(timezone.utc).isoformat()))
                print("[news-stream] connected; waiting for headlines")
                backoff = 1
                while True:
                    msg = ws.recv()
                    data = json.loads(msg)
                    for m in data if isinstance(data, list) else [data]:
                        if m.get("T") == "error":
                            _write(STATUS(), dict(state="error", msg=m.get("msg"), code=m.get("code"),
                                                  at=datetime.now(timezone.utc).isoformat()))
                            if m.get("code") in (401, 402, 403, 404, 406):     # bad key / no permission
                                raise SystemExit(f"Alpaca news stream refused: {m.get('code')} {m.get('msg')}")
                    items = parse(data)
                    if items:
                        h.on_items(items)
                        _write(STATUS(), dict(state="connected", last_item=datetime.now(timezone.utc).isoformat()))
                    n += 1
                    if max_messages and n >= max_messages:
                        return h
        except SystemExit:
            raise
        except Exception as e:
            _write(STATUS(), dict(state="reconnecting", error=str(e)[:200], at=datetime.now(timezone.utc).isoformat()))
            print(f"[news-stream] disconnected ({e}); reconnecting in {backoff}s")
            if max_messages:
                return h
            time.sleep(backoff)
            backoff = min(backoff * 2, 60)
