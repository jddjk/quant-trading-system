"""FRED macro provider via the public fredgraph CSV endpoint (no API key)."""
from __future__ import annotations

import io

import pandas as pd
import requests

from .base import BaseMacroProvider

URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={}"


class FredProvider(BaseMacroProvider):
    def series(self, ids, start):
        out = {}
        for sid in ids:
            try:
                r = requests.get(URL.format(sid), timeout=30)
                r.raise_for_status()
                s = pd.read_csv(io.StringIO(r.text), index_col=0, parse_dates=True, na_values=".").iloc[:, 0]
                out[sid] = s.astype(float)
            except Exception as e:  # macro is optional context; never crash the run
                print(f"[fred] {sid} unavailable: {e}")
        if not out:
            return pd.DataFrame()
        return pd.DataFrame(out).loc[start:]
