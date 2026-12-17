"""Guards against committing broken state (e.g. unresolved merge conflicts from GitHub Desktop)."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _tracked(*patterns):
    out = subprocess.run(["git", "ls-files", *patterns], cwd=ROOT, capture_output=True, text=True).stdout
    return [ROOT / p for p in out.splitlines() if p]


def test_no_merge_conflict_markers():
    bad = []
    for f in _tracked("*.json", "*.jsonl", "*.csv", "*.md", "*.py", "*.txt", "*.yml", "paper/ACTIVE"):
        try:
            for line in f.read_text(errors="ignore").splitlines():
                if line.startswith(("<<<<<<< ", ">>>>>>> ")):
                    bad.append(str(f.relative_to(ROOT)))
                    break
        except (FileNotFoundError, IsADirectoryError):
            pass
    assert not bad, f"unresolved merge conflicts in: {bad}"


def test_state_files_are_valid_json():
    bad = []
    for f in _tracked("paper/*/state.json", "models/*/meta.json", "models/*/deep.json"):
        try:
            json.loads(f.read_text())
        except Exception as e:
            bad.append(f"{f.relative_to(ROOT)}: {e}")
    assert not bad, bad
