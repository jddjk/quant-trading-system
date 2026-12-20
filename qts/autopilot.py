"""Local autopilot: runs the paper-trading step every US trading day until an end date.

    python -m qts autopilot --until 2027-05-07 [--strategy NAME ...] [--at 16:45]

* Runs once immediately (initialises new accounts or catches up), then every weekday at --at New York time
  (after the 16:00 close, once daily bars are published). Holidays are harmless: nothing new to process.
* Each daily step runs in a separate process: a crash or a memory leak cannot kill the scheduler.
* Robust to sleep, reboots and missed days: the next run catches up automatically.
* Keeps the computer awake while running (Windows / macOS).
* Stops after the run on the --until date and writes paper/FINAL_REPORT_<until>.md.
"""
from __future__ import annotations

import json
import logging
import os
import platform
import shutil
import subprocess
import sys
import time
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")


def next_run(now: datetime, at: tuple[int, int] = (16, 45)) -> datetime:
    """Next weekday at `at` New York time strictly after `now` (any tz-aware datetime)."""
    n = now.astimezone(NY)
    cand = n.replace(hour=at[0], minute=at[1], second=0, microsecond=0)
    if cand <= n:
        cand += timedelta(days=1)
    while cand.weekday() >= 5:
        cand += timedelta(days=1)
    return cand


def keep_awake(log):
    """Prevent idle sleep while the autopilot runs (best effort)."""
    try:
        if platform.system() == "Windows":
            import ctypes
            ES_CONTINUOUS, ES_SYSTEM_REQUIRED = 0x80000000, 0x00000001
            ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED)
            log.info("Windows: idle sleep disabled while the autopilot runs")
        elif platform.system() == "Darwin" and shutil.which("caffeinate"):
            subprocess.Popen(["caffeinate", "-i", "-w", str(os.getpid())])
            log.info("macOS: caffeinate keeps the Mac awake while the autopilot runs")
        else:
            log.info("Linux: make sure the machine does not suspend (e.g. systemd-inhibit or power settings)")
    except Exception as e:      # never fatal
        log.warning(f"could not disable sleep: {e}")


def _cmd(args: list[str]) -> list[str]:
    if getattr(sys, "frozen", False):
        return [sys.executable] + args
    return [sys.executable, "-m", "qts"] + args


def daily_step(strategies: list[str], log, retries: int = 3, wait_s: int = 600) -> bool:
    args = ["paper", "run"] + sum((["--strategy", s] for s in strategies), [])
    for attempt in range(1, retries + 1):
        log.info(f"paper step (attempt {attempt}): {' '.join(args)}")
        cwd = None if getattr(sys, "frozen", False) else str(Path(__file__).resolve().parent.parent)
        p = subprocess.run(_cmd(args), capture_output=True, text=True, env=os.environ.copy(), cwd=cwd)
        for line in (p.stdout + p.stderr).splitlines():
            if line.strip() and ("NAV" in line or "ERROR" in line or "starting" in line or "Traceback" in line
                                 or "retrain" in line or "deep model" in line):
                log.info("  " + line.strip())
        if p.returncode == 0:
            return True
        log.warning(f"paper step failed (exit {p.returncode}); last output:\n{(p.stdout + p.stderr)[-1500:]}")
        if attempt < retries:
            time.sleep(wait_s)
    return False


def final_report(root: Path, until: date, log):
    lb = root / "paper" / "LEADERBOARD.md"
    out = root / "paper" / f"FINAL_REPORT_{until}.md"
    body = lb.read_text() if lb.exists() else "(no leaderboard found)"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(f"# Paper-trading period finished ({until})\n\n"
                   f"Generated {datetime.now(NY):%Y-%m-%d %H:%M} New York time.\n"
                   f"Per-account details: paper/<strategy>/REPORT.md\n\n" + body)
    log.info(f"final report written: {out}")


def preview_step(strategies: list[str], log) -> None:
    """After each daily update: refresh the candidate preview (read-only) for the dashboard."""
    args = ["preview"] + sum((["--strategy", s] for s in strategies), [])
    cwd = None if getattr(sys, "frozen", False) else str(Path(__file__).resolve().parent.parent)
    p = subprocess.run(_cmd(args), capture_output=True, text=True, env=os.environ.copy(), cwd=cwd)
    log.info("candidate preview " + ("updated" if p.returncode == 0 else f"failed: {(p.stdout + p.stderr)[-300:]}"))


def broker_step(broker: str, strategy: str, log) -> bool:
    """Execute today's pending decision in the real account (only does anything when armed & a decision exists)."""
    args = ["broker", "sync", "--broker", broker, "--strategy", strategy, "--execute"]
    cwd = None if getattr(sys, "frozen", False) else str(Path(__file__).resolve().parent.parent)
    log.info(f"broker step: {' '.join(args)}")
    p = subprocess.run(_cmd(args), capture_output=True, text=True, env=os.environ.copy(), cwd=cwd)
    for line in (p.stdout + p.stderr).splitlines()[-25:]:
        if line.strip():
            log.info("  " + line.strip())
    return p.returncode == 0


def armed_strategy(broker: str, default: str) -> str:
    """The strategy currently armed on `broker` (so switching strategy in the dashboard needs no restart)."""
    try:
        from .brokers.live import armed_strategies
        a = armed_strategies(broker)
        return a[0][0] if a else default
    except Exception:
        return default


def _armed(broker: str, strategy: str) -> dict:
    from .config import ROOT
    p = ROOT / "broker_state" / f"{broker}__{strategy}.json"
    try:
        return (json.loads(p.read_text()).get("armed") or {}) if p.exists() else {}
    except Exception:
        return {}


def guard_step(broker: str, strategy: str, log) -> None:
    args = ["broker", "guard", "--broker", broker, "--strategy", strategy]
    cwd = None if getattr(sys, "frozen", False) else str(Path(__file__).resolve().parent.parent)
    p = subprocess.run(_cmd(args), capture_output=True, text=True, env=os.environ.copy(), cwd=cwd)
    out = [x.strip() for x in (p.stdout + p.stderr).splitlines() if x.strip()]
    if any("FIRED" in x or "GAP GUARD" in x for x in out) or p.returncode != 0:
        for line in out[-15:]:
            log.info("  " + line)


def news_step(broker: str, strategy: str, log) -> None:
    args = ["broker", "news-watch", "--broker", broker, "--strategy", strategy]
    cwd = None if getattr(sys, "frozen", False) else str(Path(__file__).resolve().parent.parent)
    p = subprocess.run(_cmd(args), capture_output=True, text=True, env=os.environ.copy(), cwd=cwd)
    out = [x.strip() for x in (p.stdout + p.stderr).splitlines() if x.strip()]
    if any("news:" in x or "pending" in x or "Traceback" in x for x in out) or p.returncode != 0:
        for line in out[-15:]:
            log.info("  " + line)


class StreamSupervisor:
    """Keeps a background helper running while it is enabled: `qts broker news-stream` (news watch + stream
    + Alpaca keys) or `qts broker intraday` (intraday risk monitor)."""
    def __init__(self, broker: str, log, popen=subprocess.Popen, action: str = "news-stream"):
        self.broker, self.log, self.popen, self.proc, self.fails = broker, log, popen, None, 0
        self.action = action

    def wanted(self) -> bool:
        from .fees import settings as _s
        s = _s()
        if self.action == "intraday":
            return bool(s.get("intraday_monitor"))
        return bool(s.get("news_watch") and s.get("news_stream") and os.environ.get("APCA_API_KEY_ID")
                    and os.environ.get("APCA_API_SECRET_KEY"))

    def tick(self):
        if not self.wanted():
            if self.proc and self.proc.poll() is None:
                self.proc.terminate()
                self.log.info(f"{self.action} stopped (turned off)")
            self.proc = None
            return
        if self.proc is not None and self.proc.poll() is None:
            return
        if self.proc is not None:
            self.fails += 1
            self.log.info(f"{self.action} exited (code {self.proc.returncode}); restarting")
        if self.fails > 20:
            return
        from .config import ROOT
        cwd = None if getattr(sys, "frozen", False) else str(Path(__file__).resolve().parent.parent)
        out = open(ROOT / "logs" / f"{self.action}.out", "a")
        self.proc = self.popen(_cmd(["broker", self.action, "--broker", self.broker]), stdout=out,
                               stderr=subprocess.STDOUT, env=os.environ.copy(), cwd=cwd)
        self.log.info(f"{self.action} started")

    def stop(self):
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()


def on_battery() -> bool:
    """True when a laptop runs on battery (the hourly re-evaluation then waits for the charger)."""
    try:
        import psutil
        b = psutil.sensors_battery()
        return bool(b is not None and not b.power_plugged)
    except Exception:
        return False


def refresh_step(strategies: list[str], log, now: datetime | None = None) -> None:
    """Hourly: re-evaluate candidates / targets at live prices (during the US session), and the intel report."""
    from .fees import settings as _s
    cfg = _s()
    cwd = None if getattr(sys, "frozen", False) else str(Path(__file__).resolve().parent.parent)
    ny = (now or datetime.now(NY)).astimezone(NY)
    if cfg.get("hourly_refresh", True) and ny.weekday() < 5 and (9, 30) <= (ny.hour, ny.minute) <= (16, 15) \
            and strategies and not (cfg.get("skip_on_battery", True) and on_battery()):
        args = ["preview", "--provisional"] + sum((["--strategy", s] for s in strategies), [])
        p = subprocess.run(_cmd(args), capture_output=True, text=True, env=os.environ.copy(), cwd=cwd)
        log.info("hourly re-evaluation " + ("done" if p.returncode == 0 else f"failed: {(p.stdout + p.stderr)[-200:]}"))
        p = subprocess.run(_cmd(["letf"]), capture_output=True, text=True, env=os.environ.copy(), cwd=cwd)
        log.info("leveraged-ETF screen " + ("updated" if p.returncode == 0 else f"failed: {(p.stdout + p.stderr)[-200:]}"))
    if cfg.get("stock_screen_monthly", True):
        screen_step(log)
    if cfg.get("intel_enabled"):
        p = subprocess.run(_cmd(["intel", "--hours", "1"]), capture_output=True, text=True, env=os.environ.copy(),
                           cwd=cwd)
        log.info("intel report " + ((p.stdout.strip().splitlines() or ["done"])[-1] if p.returncode == 0
                                    else f"failed: {(p.stdout + p.stderr)[-200:]}"))


def screen_step(log) -> None:
    """Once a month (after the month closes): refresh the all-US stock screen in the background. Only on PCs that
    already have the stock data (python -m qts.research.stock_data prices / sec)."""
    try:
        from .research import stock_screen as SS
        if (SS.SD.DATA / "prices").exists() and SS.stale():
            p = SS.start_background(prices=True, sec=True)
            if p is not None:
                log.info(f"stock screen: monthly refresh started in the background (log {SS.SD.DATA / 'screen_refresh.log'})")
    except Exception as e:                                   # never stop the autopilot for the screen
        log.info(f"stock screen refresh not started: {e}")


def next_hour(now: datetime) -> datetime:
    return now.replace(minute=5, second=0, microsecond=0) + (timedelta(hours=1) if now.minute >= 5 else timedelta(0))


def next_guard(now: datetime, every_min: int = 30) -> datetime:
    m = (now.minute // every_min + 1) * every_min
    return now.replace(minute=0, second=0, microsecond=0) + timedelta(minutes=m)


def run(until: date, strategies: list[str], at: tuple[int, int] = (16, 45), clock=None, sleeper=time.sleep,
        broker: tuple | None = None, preview: list[str] | None = None, awake: bool = True):
    from .config import ROOT
    clock = clock or (lambda: datetime.now(NY))
    (ROOT / "logs").mkdir(parents=True, exist_ok=True)
    log = logging.getLogger("qts.autopilot")
    if not log.handlers:
        log.setLevel(logging.INFO)
        fmt = logging.Formatter("%(asctime)s %(message)s", "%Y-%m-%d %H:%M:%S")
        for h in (logging.StreamHandler(sys.stdout), logging.FileHandler(ROOT / "logs" / "autopilot.log")):
            h.setFormatter(fmt)
            log.addHandler(h)
    log.info(f"QTS autopilot started. Data folder: {ROOT}")
    log.info(f"Strategies: {', '.join(strategies) if strategies else 'all in paper/ACTIVE (or the default set)'}")
    log.info(f"Runs every weekday at {at[0]:02d}:{at[1]:02d} New York time until {until} (inclusive).")
    if broker:
        log.info(f"Broker step: {broker[1]} -> {broker[0]} every weekday at {broker[2][0]:02d}:{broker[2][1]:02d} "
                 f"New York (sends orders only while armed: `qts broker arm`)")
    if awake:
        keep_awake(log)

    base = list(strategies)

    def cur():
        """(paper strategies, preview strategies, broker tuple) re-read every loop: follows the armed strategy."""
        if not broker:
            return base, (preview if preview is not None else ["v5_deep_100"]), None
        b = (broker[0], armed_strategy(broker[0], broker[1]), broker[2])
        ss = list(base)
        if ss and b[1] not in ss:
            ss.append(b[1])
        elif not ss:
            from .paper.runner import active_strategies
            act = active_strategies()
            ss = [] if b[1] in act else act + [b[1]]
        return ss, (preview if preview is not None else [b[1]]), b

    strategies, pv, broker_now = cur()
    sups = [StreamSupervisor(broker[0], log), StreamSupervisor(broker[0], log, action="intraday")] if broker else []
    for sup in sups:
        sup.tick()
    if daily_step(strategies, log) and pv:              # initialise / catch up now
        preview_step(pv, log)
    while True:
        strategies, pv, broker_now = cur()
        events = [(next_run(clock(), at), "paper")]
        if broker:
            events.append((next_run(clock(), broker[2]), "broker"))
            if float(_armed(broker_now[0], broker_now[1]).get("guard_drop") or 0) > 0:
                events.append((next_guard(clock()), "guard"))
            from .fees import settings as _settings
            ns = _settings()
            if ns.get("news_watch") and _armed(broker_now[0], broker_now[1]):
                events.append((next_guard(clock(), int(ns.get("news_watch_every_min", 15))), "news"))
        events.append((next_hour(clock()), "refresh"))
        target, kind = min(events)
        if target.date() > until:
            break
        if kind not in ("guard", "news", "refresh"):
            log.info(f"next {kind} run: {target:%a %Y-%m-%d %H:%M} New York "
                     f"({target.astimezone():%a %H:%M} local time)")
        while clock() < target:                         # wall-clock polling: survives sleep/hibernate
            sleeper(min(60.0, max(1.0, (target - clock()).total_seconds())))
            for sup in sups:
                sup.tick()                              # keep the news stream / intraday monitor alive
        if kind == "paper":
            if daily_step(strategies, log) and pv:
                preview_step(pv, log)
                if broker and _armed(broker_now[0], broker_now[1]).get("sessions") == "extended":
                    broker_step(broker_now[0], broker_now[1], log)    # after-market: act on the new close now
        elif kind == "guard":
            guard_step(broker_now[0], broker_now[1], log)
        elif kind == "news":
            news_step(broker_now[0], broker_now[1], log)
        elif kind == "refresh":
            refresh_step(pv or [], log, now=clock())
        else:
            broker_step(broker_now[0], broker_now[1], log)
    for sup in sups:
        sup.stop()
    final_report(ROOT, until, log)
    log.info("autopilot finished.")
