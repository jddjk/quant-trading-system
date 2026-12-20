"""Background model runner: the autopilot in a hidden, low-priority process (no window, no live orders).

    python -m qts service --start     # start it (returns at once)
    python -m qts service --stop
    python -m qts service --status

What it runs (the same steps as `qts autopilot`, paper only):
  * after every US close: the paper step of every active account and the candidate preview;
  * every hour in the US session: the models re-evaluated at live prices for the chosen strategies
    (settings: background_models), the leveraged-ETF screen, and the market-intel report if it is on;
  * once a month: the all-US stock screen.
Load: below-normal CPU priority, 2 threads, one step at a time; the hourly re-evaluation pauses on battery; the
computer may sleep (missed steps are caught up on wake). It never arms a broker or sends orders. If a
`qts autopilot` window is already running, the service does not start (two schedulers would race).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from datetime import date, timedelta
from pathlib import Path

HOME = Path(os.environ.get("QTS_HOME", Path.home() / "QTS"))
LOCK = HOME / "logs" / "service.json"
LOG = HOME / "logs" / "autopilot.log"
REPO = Path(__file__).resolve().parents[1]
DEFAULT_MODELS = ["v5_deep_100", "v7_adaptive_fee", "v7_adaptive_fee_lev150", "v8_deep_ens_220_fee",
                  "v8_mix_stocks_tqqq", "v8_mix_lev150_tqqq"]


def _procs():
    import psutil
    for p in psutil.process_iter(["pid", "cmdline"]):
        try:
            yield p, " ".join(p.info["cmdline"] or [])
        except Exception:
            continue


def status() -> dict | None:
    """{'pid', 'started', 'models'} of the running service, or None."""
    if not LOCK.exists():
        return None
    try:
        import psutil
        info = json.loads(LOCK.read_text())
        p = psutil.Process(int(info["pid"]))
        if "qts" in " ".join(p.cmdline()) and "service" in " ".join(p.cmdline()):
            return info
    except Exception:
        pass
    return None


def other_autopilots() -> list[int]:
    """PIDs of `qts autopilot` processes started by hand (a console window)."""
    return [p.pid for p, cl in _procs() if " qts autopilot" in f" {cl}" or "-m qts autopilot" in cl]


def models() -> list[str]:
    from .fees import settings
    return list(settings().get("background_models") or DEFAULT_MODELS)


def start() -> str:
    if status():
        return "already running"
    if other_autopilots():
        return "not started: a qts autopilot window is already running (close it first)"
    exe = Path(sys.executable)
    pyw = exe.with_name("pythonw.exe") if sys.platform == "win32" and exe.with_name("pythonw.exe").exists() else exe
    flags = 0
    if sys.platform == "win32":
        flags = subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS | \
            subprocess.CREATE_NEW_PROCESS_GROUP
    env = dict(os.environ, QTS_HOME=str(HOME), QTS_THREADS="2", OMP_NUM_THREADS="2", MKL_NUM_THREADS="2")
    LOG.parent.mkdir(parents=True, exist_ok=True)
    subprocess.Popen([str(pyw), "-m", "qts", "service", "--run"], cwd=str(REPO), env=env, creationflags=flags,
                     stdout=subprocess.DEVNULL, stderr=open(HOME / "logs" / "service_err.log", "a"),
                     start_new_session=sys.platform != "win32")
    for _ in range(40):
        time.sleep(0.25)
        if status():
            return "started"
    return "starting"


def stop() -> str:
    info = status()
    if not info:
        return "not running"
    import psutil
    p = psutil.Process(int(info["pid"]))
    for c in p.children(recursive=True):
        c.terminate()
    p.terminate()
    LOCK.unlink(missing_ok=True)
    return "stopped"


def run_forever() -> None:
    try:
        import psutil
        p = psutil.Process()
        p.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS if sys.platform == "win32" else 10)
    except Exception:
        pass
    os.environ.setdefault("QTS_THREADS", "2")
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    ms = models()
    LOCK.write_text(json.dumps(dict(pid=os.getpid(), started=time.strftime("%Y-%m-%d %H:%M:%S"), models=ms)))
    from .autopilot import run
    try:
        run(date.today() + timedelta(days=3650), [], preview=ms, awake=False)
    finally:
        LOCK.unlink(missing_ok=True)


def recent_log(n: int = 15) -> list[str]:
    if not LOG.exists():
        return []
    with open(LOG, "rb") as f:
        f.seek(0, 2)
        f.seek(max(0, f.tell() - 20000))
        return f.read().decode("utf-8", "replace").splitlines()[-n:]


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(prog="qts service")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--start", action="store_true")
    g.add_argument("--stop", action="store_true")
    g.add_argument("--run", action="store_true", help="(internal) run in this process")
    a = ap.parse_args(argv)
    if a.run:
        run_forever()
    elif a.start:
        print(start())
    elif a.stop:
        print(stop())
    else:
        s = status()
        print(f"running (pid {s['pid']}, since {s['started']}, models {', '.join(s['models'])})" if s
              else "not running")


if __name__ == "__main__":
    main()
