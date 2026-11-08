import shutil
from pathlib import Path

import pytest

from qts.engine import Context, Engine
from qts.strategies import registry

EX = Path(__file__).resolve().parents[1] / "examples"


def test_user_json_and_plugin_strategies(tmp_path, synth_md):
    (tmp_path / "strategies").mkdir()
    (tmp_path / "plugins").mkdir()
    shutil.copy(EX / "strategies" / "v2b_no_dro.json", tmp_path / "strategies")
    shutil.copy(EX / "plugins" / "low_vol.py", tmp_path / "plugins")
    registry.load_user_strategies(tmp_path)
    assert {"v2b_no_dro", "example_low_vol_25"} <= set(registry.names())
    assert registry.get("v2b_no_dro").fingerprint() != registry.get("v2_residual_robust").fingerprint()
    ctx = Context.build(synth_md)
    s = registry.get("example_low_vol_25").bind(ctx, "walkforward", first_test_pos=500)
    eng = Engine(ctx, s)
    for d in ctx.dates[500:520]:
        eng.step(d)
    assert len(eng.trades) > 0


def test_duplicate_names_rejected(tmp_path):
    (tmp_path / "strategies").mkdir()
    (tmp_path / "strategies" / "dup.json").write_text('{"name": "v1_decile_lgbm", "base": "decile", "params": {}}')
    with pytest.raises(ValueError):
        registry.load_user_strategies(tmp_path)


def test_unknown_param_rejected(tmp_path):
    (tmp_path / "strategies").mkdir()
    (tmp_path / "strategies" / "bad.json").write_text('{"name": "bad1", "base": "decile", "params": {"nope": 1}}')
    with pytest.raises(ValueError):
        registry.load_user_strategies(tmp_path)
