import argparse

ap = argparse.ArgumentParser(prog="qts.letf_screen")
ap.add_argument("--validate", action="store_true", help="walk-forward check of the ranking and target ranges")
ap.add_argument("--top", type=int, default=15)
a = ap.parse_args()
if a.validate:
    from .validate import run as v
    v()
else:
    from .model import run
    run(a.top)
