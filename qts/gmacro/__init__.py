"""Global-macro research: point-in-time macro data, ~70 macro signals, cross-asset signal stacking.

    python -m qts.gmacro.experiment          full experiment -> reports/gmacro/GMACRO.md (+ csv)

Modules: catalog (what is fetched, with publication lags), data (fetch + point-in-time alignment),
signals (causal features), learners (online stackers), experiment (grid, oracle, report).
"""
