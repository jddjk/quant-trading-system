"""Leak-free splitting: purged + embargoed walk-forward and CPCV."""
from __future__ import annotations

from itertools import combinations

import numpy as np
import pandas as pd


def walk_forward_schedule(dates: pd.DatetimeIndex, first_test_pos: int, step: int,
                          horizon: int, embargo: int):
    """Yield (train_end_date, test_start, test_end) for an expanding window.

    Purging: a sample dated d has a label covering (d, d+horizon+1], so only
    samples with pos(d) <= test_start_pos - horizon - 1 - embargo are used.
    """
    n = len(dates)
    pos = first_test_pos
    while pos < n:
        train_end_pos = pos - horizon - 1 - embargo
        end = min(pos + step, n) - 1
        if train_end_pos > 0:
            yield dates[train_end_pos], dates[pos], dates[end]
        pos += step


def cpcv_splits(dates: pd.DatetimeIndex, n_groups: int = 6, k_test: int = 2,
                horizon: int = 20, embargo: int = 5):
    """Combinatorial purged CV (Lopez de Prado). Yields (train_mask, test_mask) over dates."""
    n = len(dates)
    bounds = np.linspace(0, n, n_groups + 1).astype(int)
    groups = [(bounds[i], bounds[i + 1]) for i in range(n_groups)]
    for test_ids in combinations(range(n_groups), k_test):
        test = np.zeros(n, bool)
        train = np.ones(n, bool)
        for g in test_ids:
            a, b = groups[g]
            test[a:b] = True
            train[max(0, a - horizon - 1):min(n, b + embargo)] = False  # purge before, embargo after
        yield train, test
