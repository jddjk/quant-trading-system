"""Golden-master tests: frozen strategies must keep producing the same results.

If one of these fails, a shared module changed behaviour for a strategy whose
paper account is already running. Either revert, or make the change opt-in via
a new strategy name. Regenerate goldens ONLY for strategies with no live account:
    QTS_REGEN_GOLDEN=1 pytest tests/test_regression.py
"""
import json
import os
from pathlib import Path

import pytest

from qts.engine import Context, Engine
from qts.strategies import registry

GOLDEN = Path(__file__).parent / "golden" / "strategies.json"
FROZEN = ["v1_decile_lgbm", "v2_residual_robust", "base_momentum_12_1", "base_regime_qqq",
          "v3_alpha_trend", "v3_alpha_trend_lev130", "v4_risk1_130", "v4_risk2_220", "v4_risk3_300"]


def _run(name, md):
    ctx = Context.build(md)
    start = 520
    s = registry.get(name).bind(ctx, "walkforward", first_test_pos=start)
    eng = Engine(ctx, s, mode="adjusted")
    for d in ctx.dates[start:start + 120]:
        eng.step(d)
    return dict(fingerprint=s.fingerprint(), final_nav=round(eng.ledger[-1]["nav"], 2),
                n_trades=len(eng.trades))


# deep strategies: XLA float results may differ across CPUs, so only the definition (fingerprint) is pinned
FINGERPRINT_ONLY = ["v5_meta_kelly_shift", "v5_deep_ens_100", "v5_deep_100", "v5_deep_ens_130", "v5_deep_ens_220"]


@pytest.mark.parametrize("name", FINGERPRINT_ONLY)
def test_frozen_fingerprint(name):
    gold = json.loads(GOLDEN.read_text()) if GOLDEN.exists() else {}
    fp = registry.get(name).fingerprint()
    key = f"fp:{name}"
    if os.environ.get("QTS_REGEN_GOLDEN") or key not in gold:
        gold[key] = fp
        GOLDEN.write_text(json.dumps(gold, indent=1, sort_keys=True))
        pytest.skip("golden written")
    assert fp == gold[key], "strategy definition changed: use a new strategy name"


@pytest.mark.parametrize("name", FROZEN)
def test_frozen_strategy(name, synth_md):
    got = _run(name, synth_md)
    gold = json.loads(GOLDEN.read_text()) if GOLDEN.exists() else {}
    if os.environ.get("QTS_REGEN_GOLDEN") or name not in gold:
        gold[name] = got
        GOLDEN.write_text(json.dumps(gold, indent=1, sort_keys=True))
        pytest.skip("golden written")
    exp = gold[name]
    assert got["fingerprint"] == exp["fingerprint"], "strategy definition changed: use a new strategy name"
    # 1.5%: different CI CPUs produce slightly different numerical paths (seen: 0.7% on v1 between runner types);
    # definition changes are caught exactly by the fingerprint check above
    assert got["final_nav"] == pytest.approx(exp["final_nav"], rel=1.5e-2)
    assert got["n_trades"] == pytest.approx(exp["n_trades"], rel=0.05)
