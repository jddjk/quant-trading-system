import json

import qts.paper.preview as P
import qts.paper.runner as R
from qts.engine import Context


def test_preview_is_read_only_and_writes_ranking(synth_md, tmp_path, monkeypatch):
    monkeypatch.setattr(R, "load_market_data", lambda max_age_h=0: synth_md)
    monkeypatch.setattr(R, "_complete_dates", lambda d: d)
    monkeypatch.setattr(P, "_complete_dates", lambda d: d)
    monkeypatch.setattr(P, "ROOT", tmp_path)
    paper, models = tmp_path / "paper", tmp_path / "models"
    monkeypatch.setattr(R, "PAPER_DIR", paper)
    monkeypatch.setattr(R, "MODELS_DIR", models)
    monkeypatch.setattr(P.AccountPaths, "for_strategy", classmethod(
        lambda cls, n, p=paper, m=models: R.AccountPaths(p / n, m / n)))
    R.run(["v3_alpha_trend"], paper_dir=paper, models_dir=models, _test_init_date=str(synth_md.stocks.close.index[650].date()))
    before = (paper / "v3_alpha_trend" / "state.json").read_text()
    out = P.preview(["v3_alpha_trend"], ctx=Context.build(synth_md))
    r = out["v3_alpha_trend"]
    assert len(r) > 10 and {"rank", "p_top", "mu", "would_hold_weight", "signals"} <= set(r.columns)
    assert (tmp_path / "previews" / "v3_alpha_trend" / "latest.csv").exists()
    assert (paper / "v3_alpha_trend" / "state.json").read_text() == before          # account untouched
