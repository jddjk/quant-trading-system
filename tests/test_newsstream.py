import json

import pytest

from qts import newsstream


class FakeWS:
    def __init__(self, frames):
        self.frames, self.sent = list(frames), []

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def send(self, m):
        self.sent.append(json.loads(m))

    def recv(self):
        return self.frames.pop(0)


def frame(*items):
    return json.dumps([dict(T="n", id=i, headline=h, summary="", created_at="2026-11-10T14:30:00Z", symbols=s,
                            source="benzinga") for i, h, s in items])


def test_parse_and_filter_and_react(tmp_path, monkeypatch):
    monkeypatch.setattr(newsstream, "ROOT", tmp_path)
    monkeypatch.setenv("APCA_API_KEY_ID", "k")
    monkeypatch.setenv("APCA_API_SECRET_KEY", "s")
    calls = []

    def react(broker, strat, only, sources, wait_lock_s):
        art = sources[0][1](only[0], 1)[0]
        calls.append((strat, only, art["title"]))
        return {"acted": []}
    h = newsstream.Handler("toss", lambda: "v5_deep_100", react=react, watched_fn=lambda: {"AMD", "NVDA"})
    ws = FakeWS([json.dumps([{"T": "success", "msg": "authenticated"}]),
                 frame((1, "AMD cuts guidance", ["AMD"]), (2, "Unrelated co news", ["XYZ"])),
                 frame((1, "AMD cuts guidance", ["AMD"]), (3, "NVDA and BRK.B deal", ["NVDA", "BRK.B"]))])
    newsstream.run("toss", lambda: "v5_deep_100", connect=lambda *a, **k: ws, max_messages=3, handler=h)
    assert ws.sent[0]["action"] == "auth" and ws.sent[1] == {"action": "subscribe", "news": ["*"]}
    assert calls == [("v5_deep_100", ["AMD"], "AMD cuts guidance"), ("v5_deep_100", ["NVDA"], "NVDA and BRK.B deal")]
    log = [json.loads(x) for x in (tmp_path / "logs" / "newsstream.jsonl").read_text().splitlines()]
    assert len(log) == 3 and log[0]["lag_s"] is not None        # every headline logged with its delay


def test_bad_key_stops(tmp_path, monkeypatch):
    monkeypatch.setattr(newsstream, "ROOT", tmp_path)
    monkeypatch.setenv("APCA_API_KEY_ID", "k")
    monkeypatch.setenv("APCA_API_SECRET_KEY", "s")
    ws = FakeWS([json.dumps([{"T": "error", "code": 402, "msg": "auth failed"}])])
    with pytest.raises(SystemExit, match="refused"):
        newsstream.run("toss", lambda: "s", connect=lambda *a, **k: ws, handler=newsstream.Handler(
            "toss", lambda: "s", react=lambda *a, **k: {}, watched_fn=lambda: set()))


def test_missing_keys(monkeypatch):
    monkeypatch.delenv("APCA_API_KEY_ID", raising=False)
    with pytest.raises(SystemExit, match="APCA_API_KEY_ID"):
        newsstream.run("toss", lambda: "s")


def test_supervisor_starts_only_when_wanted(tmp_path, monkeypatch):
    import logging
    from qts import autopilot, fees
    monkeypatch.setattr(fees, "ROOT", tmp_path)
    monkeypatch.setattr("qts.config.ROOT", tmp_path)
    (tmp_path / "logs").mkdir()
    started = []

    class P:
        returncode = None

        def poll(self):
            return None

        def terminate(self):
            started.append("stop")
    sup = autopilot.StreamSupervisor("toss", logging.getLogger("t"), popen=lambda *a, **k: started.append("start") or P())
    monkeypatch.setenv("APCA_API_KEY_ID", "k")
    monkeypatch.setenv("APCA_API_SECRET_KEY", "s")
    sup.tick()
    assert started == []                                   # news watch off
    fees.save_settings(news_watch=True)
    sup.tick()
    sup.tick()
    assert started == ["start"]                            # started once, kept alive
    fees.save_settings(news_watch=False)
    sup.tick()
    assert started == ["start", "stop"]
