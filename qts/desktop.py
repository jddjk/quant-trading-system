"""QTS as a desktop app (Windows first; macOS / Linux open the browser).

    python -m qts app                     # start the dashboard (no console window) and open it in its own window
    python -m qts app --install           # desktop + Start-menu shortcuts "QTS Dashboard"
    python -m qts app --autostart on      # open QTS when you sign in to Windows (--background: server only)
    python -m qts app --autostart off

The window is Microsoft Edge (or Chrome) in app mode: no tabs or address bar, its own taskbar icon. The dashboard
server keeps running in the background after the window closes, so reopening is instant; Settings -> Quit stops it.
Shortcuts point at this checkout's .venv\\Scripts\\pythonw.exe (no console window).
"""
from __future__ import annotations

import os
import shutil
import socket
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

APP_NAME = "QTS Dashboard"
REPO = Path(__file__).resolve().parents[1]
HOME = Path(os.environ.get("QTS_HOME", Path.home() / "QTS"))
DEFAULT_PORT = 8501


def port_open(port: int, host: str = "127.0.0.1") -> bool:
    with socket.socket() as s:
        s.settimeout(0.3)
        return s.connect_ex((host, port)) == 0


def python_exe(console: bool = False) -> str:
    """The interpreter of this checkout; pythonw.exe (no console window) when available on Windows."""
    exe = Path(sys.executable)
    if sys.platform == "win32" and not console:
        w = exe.with_name("pythonw.exe")
        if w.exists():
            return str(w)
    return str(exe)


def server_cmd(port: int) -> list[str]:
    app = REPO / "qts" / "gui" / "app.py"
    return [python_exe(console=True), "-m", "streamlit", "run", str(app), "--server.port", str(port),
            "--server.headless", "true", "--browser.gatherUsageStats", "false"]


def start_server(port: int = DEFAULT_PORT) -> subprocess.Popen:
    env = dict(os.environ)
    env.setdefault("QTS_HOME", str(HOME))
    (HOME / "logs").mkdir(parents=True, exist_ok=True)
    log = open(HOME / "logs" / "dashboard.log", "a", encoding="utf-8")
    flags = 0
    if sys.platform == "win32":
        flags = subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP
    return subprocess.Popen(server_cmd(port), cwd=str(REPO), env=env, stdout=log, stderr=subprocess.STDOUT,
                            creationflags=flags, start_new_session=sys.platform != "win32")


def app_browser() -> str | None:
    """Edge or Chrome executable for an app-mode window."""
    cands = []
    if sys.platform == "win32":
        for base in (os.environ.get("ProgramFiles(x86)"), os.environ.get("ProgramFiles"),
                     os.environ.get("LOCALAPPDATA")):
            if base:
                cands += [Path(base) / "Microsoft" / "Edge" / "Application" / "msedge.exe",
                          Path(base) / "Google" / "Chrome" / "Application" / "chrome.exe"]
    elif sys.platform == "darwin":
        cands += [Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
                  Path("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge")]
    for c in cands:
        if c.exists():
            return str(c)
    for n in ("microsoft-edge", "google-chrome", "chromium", "chromium-browser"):
        if shutil.which(n):
            return shutil.which(n)
    return None


def open_window(url: str) -> None:
    b = app_browser()
    if b:
        subprocess.Popen([b, f"--app={url}", "--window-size=1500,950"], close_fds=True)
    else:
        webbrowser.open(url)


def launch(port: int = DEFAULT_PORT, window: bool = True, wait_s: float = 90.0) -> bool:
    """Start the server unless it already runs, wait until it answers, then open the window."""
    if not port_open(port):
        start_server(port)
        t0 = time.time()
        while not port_open(port):
            if time.time() - t0 > wait_s:
                return False
            time.sleep(0.5)
    if window:
        open_window(f"http://localhost:{port}")
    return True


# --------------------------------------------------------------------------------------------- Windows shortcuts
def _ps(script: str) -> subprocess.CompletedProcess:
    return subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", script], capture_output=True,
                          text=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def folders() -> dict[str, Path]:
    """Desktop, Start-menu Programs and Startup folders of this user (OneDrive-redirected Desktop included)."""
    out = {}
    if sys.platform == "win32":
        r = _ps("[Environment]::GetFolderPath('Desktop'); [Environment]::GetFolderPath('Programs'); "
                "[Environment]::GetFolderPath('Startup')")
        parts = [p.strip() for p in r.stdout.splitlines() if p.strip()]
        if len(parts) == 3:
            out = dict(zip(("desktop", "programs", "startup"), map(Path, parts)))
    if not out:
        appdata = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
        progs = appdata / "Microsoft" / "Windows" / "Start Menu" / "Programs"
        out = {"desktop": Path.home() / "Desktop", "programs": progs, "startup": progs / "Startup"}
    return out


def icon(path: Path | None = None) -> Path:
    """A small app icon (rising chart), made once with Pillow."""
    p = path or (HOME / "qts.ico")
    if p.exists():
        return p
    from PIL import Image, ImageDraw
    im = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, 248, 248), 48, fill=(22, 33, 52, 255))
    d.line([(46, 186), (100, 128), (140, 156), (208, 70)], fill=(76, 155, 232, 255), width=22, joint="curve")
    d.polygon([(214, 54), (222, 112), (168, 76)], fill=(76, 155, 232, 255))
    for x, h in ((56, 40), (100, 62), (144, 50), (188, 84)):
        d.rectangle((x - 12, 222 - h, x + 12, 222), fill=(90, 200, 140, 200))
    p.parent.mkdir(parents=True, exist_ok=True)
    im.save(p, sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    return p


def _q(s: str) -> str:
    return "'" + str(s).replace("'", "''") + "'"


def make_shortcut(lnk: Path, args: str, description: str = APP_NAME) -> bool:
    lnk.parent.mkdir(parents=True, exist_ok=True)
    script = (f"$s=(New-Object -ComObject WScript.Shell).CreateShortcut({_q(lnk)}); "
              f"$s.TargetPath={_q(python_exe())}; $s.Arguments={_q(args)}; $s.WorkingDirectory={_q(REPO)}; "
              f"$s.IconLocation={_q(str(icon()) + ',0')}; $s.Description={_q(description)}; $s.Save()")
    r = _ps(script)
    return r.returncode == 0 and lnk.exists()


def install(desktop: bool = True, start_menu: bool = True) -> list[Path]:
    if sys.platform != "win32":
        raise SystemExit("Shortcuts are Windows-only; on macOS / Linux run: python -m qts app")
    f, made = folders(), []
    for want, key in ((desktop, "desktop"), (start_menu, "programs")):
        if want:
            lnk = f[key] / f"{APP_NAME}.lnk"
            if make_shortcut(lnk, "-m qts app"):
                made.append(lnk)
    return made


def autostart_path() -> Path:
    return folders()["startup"] / f"{APP_NAME}.lnk"


def autostart_status() -> str:
    """'off', 'window' or 'background'."""
    p = autostart_path()
    if not p.exists():
        return "off"
    r = _ps(f"(New-Object -ComObject WScript.Shell).CreateShortcut({_q(p)}).Arguments")
    return "background" if "--background" in r.stdout else "window"


def set_autostart(mode: str) -> str:
    """mode: 'off', 'window' (open the app at sign-in) or 'background' (server only, open it later)."""
    if sys.platform != "win32":
        raise SystemExit("Autostart is Windows-only for now")
    p = autostart_path()
    if mode == "off":
        p.unlink(missing_ok=True)
    else:
        make_shortcut(p, "-m qts app" + (" --background" if mode == "background" else ""),
                      f"{APP_NAME} at sign-in")
    return autostart_status()


SERVICE_LNK = "QTS Models (background).lnk"


def service_autostart() -> bool:
    return sys.platform == "win32" and (folders()["startup"] / SERVICE_LNK).exists()


def set_service_autostart(on: bool) -> bool:
    if sys.platform != "win32":
        raise SystemExit("Autostart is Windows-only for now")
    p = folders()["startup"] / SERVICE_LNK
    if on:
        make_shortcut(p, "-m qts service --start", "QTS background model runner")
    else:
        p.unlink(missing_ok=True)
    return service_autostart()


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(prog="qts app")
    ap.add_argument("--port", type=int, default=DEFAULT_PORT)
    ap.add_argument("--background", action="store_true", help="start the server only, no window")
    ap.add_argument("--install", action="store_true", help="create desktop and Start-menu shortcuts")
    ap.add_argument("--autostart", choices=["on", "off", "background"], help="open QTS when you sign in")
    a = ap.parse_args(argv)
    if a.install:
        for p in install():
            print(f"shortcut: {p}")
    if a.autostart:
        print("autostart:", set_autostart({"on": "window"}.get(a.autostart, a.autostart)))
    if not (a.install or a.autostart):
        ok = launch(a.port, window=not a.background)
        if not ok:
            print(f"the dashboard did not start; see {HOME / 'logs' / 'dashboard.log'}")
            sys.exit(1)


if __name__ == "__main__":
    main()
