# PyInstaller spec: builds a one-folder app "dist/qts" (zip it for distribution).
# Usage: pyinstaller packaging/qts.spec --noconfirm
from PyInstaller.utils.hooks import collect_all

datas, binaries, hiddenimports = [], [], []
for pkg in ("lightgbm", "cvxpy", "clarabel", "osqp", "scs", "sklearn", "scipy", "yfinance",
            "curl_cffi", "matplotlib", "qts", "zoneinfo", "tzdata"):
    try:
        d, b, h = collect_all(pkg)
        datas += d; binaries += b; hiddenimports += h
    except Exception as e:  # optional packages may be absent on some platforms
        print("collect_all skipped", pkg, e)

a = Analysis(["qts_entry.py"], pathex=[".."], binaries=binaries, datas=datas,
             hiddenimports=hiddenimports + ["matplotlib.backends.backend_agg"],
             excludes=["scs", "pyarrow", "jax", "jaxlib", "flax", "optax", "tkinter", "PyQt5", "PySide6", "IPython", "pytest"], noarchive=False)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="qts", console=True, upx=False)
coll = COLLECT(exe, a.binaries, a.datas, name="qts", upx=False)
