"""Research results for the dashboard (no Streamlit here, so it can be tested).

Every Markdown report under reports/ (committed, published results) and under ~/QTS/research (local runs) is
picked up automatically, with the CSV tables next to it, so new research shows up in the dashboard without code
changes. Put a new study in reports/<topic>/ with a Markdown report and its CSVs.
"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
TOPICS = {"": "Strategy backtests", "value": "Value investing", "gmacro": "Global macro & options",
          "stacking": "Signal stacking", "letf": "Leveraged ETFs", "diagnostics": "Diagnostics"}
_IMG = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")


def roots() -> dict[str, Path]:
    out = {"Published (reports/)": REPO / "reports", "Docs & version history (docs/)": REPO / "docs"}
    local = Path.home() / "QTS" / "research"
    if local.exists():
        out["This PC (~/QTS/research)"] = local
    return {k: v for k, v in out.items() if v.exists()}


def title(md: Path) -> str:
    try:
        for line in md.read_text(encoding="utf-8", errors="replace").splitlines()[:20]:
            if line.startswith("#"):
                return line.lstrip("#").strip()
    except OSError:
        pass
    return md.stem


def catalog(root: Path, max_depth: int = 3) -> pd.DataFrame:
    """One row per Markdown report: topic, title, path, last change, number of CSV tables beside it."""
    rows = []
    for md in sorted(root.rglob("*.md")):
        rel = md.relative_to(root)
        if len(rel.parts) > max_depth or any(p.startswith((".", "_")) or p in ("runs", "src") for p in rel.parts):
            continue
        topic = rel.parts[0] if len(rel.parts) > 1 else ""
        rows.append(dict(topic=TOPICS.get(topic, topic.replace("_", " ").capitalize()), title=title(md),
                         file=str(rel).replace("\\", "/"), updated=pd.Timestamp(md.stat().st_mtime, unit="s").floor("min"),
                         tables=len(list(md.parent.glob("*.csv")))))
    out = pd.DataFrame(rows)
    return out.sort_values("updated", ascending=False).reset_index(drop=True) if len(out) else out


def tables(md: Path) -> list[Path]:
    return sorted(md.parent.glob("*.csv"))


def pieces(md: Path) -> list[tuple[str, str]]:
    """The report split into ("md", text) and ("img", path) parts, so local images can be shown."""
    text = md.read_text(encoding="utf-8", errors="replace")
    out, pos = [], 0
    for m in _IMG.finditer(text):
        if m.start() > pos:
            out.append(("md", text[pos:m.start()]))
        src = m.group(2)
        p = (md.parent / src).resolve()
        out.append(("img", str(p)) if not src.startswith("http") and p.exists() else ("md", m.group(0)))
        pos = m.end()
    out.append(("md", text[pos:]))
    return [x for x in out if x[1].strip()]
