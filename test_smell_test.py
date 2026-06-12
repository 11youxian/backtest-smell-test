"""Behavioral tests for the free smell-test tool.

Run: python3.9 -m pytest freebie/test_smell_test.py   (or plain python exec)
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backtest_smell_test import smell_test  # noqa: E402


def _edge_returns(seed=7, n=2000):
    rng = np.random.RandomState(seed)
    mu = np.zeros(n)
    for t in range(1, n):
        mu[t] = 0.95 * mu[t - 1] + rng.normal(0.0, 0.0008)
    return pd.Series(mu + rng.normal(0.0, 0.01, n))


def test_clean_momentum_is_not_flagged():
    rets = _edge_returns()
    w = np.sign(rets.rolling(10).mean().shift(1)).fillna(0.0)
    out = smell_test(w, rets, "daily", verbose=False)
    assert out["verdict"] == "LIKELY CLEAN", out


def test_same_bar_leak_is_detected():
    rng = np.random.RandomState(3)
    rets = pd.Series(rng.normal(0.0002, 0.01, 2000))
    leaked = np.sign(rets).fillna(0.0)            # trades r[t] using sign(r[t])
    out = smell_test(leaked, rets, "daily", verbose=False)
    assert out["verdict"] == "LOOKAHEAD DETECTED", out
    assert out["scan"][0] > out["scan"][1] * 4, out   # delay-0 collapses by delay-1


def test_string_and_numeric_ppy_agree():
    rets = _edge_returns()
    w = np.sign(rets.rolling(10).mean().shift(1)).fillna(0.0)
    a = smell_test(w, rets, "daily", verbose=False)["scan"][1]
    b = smell_test(w, rets, 252, verbose=False)["scan"][1]
    assert abs(a - b) < 1e-9


if __name__ == "__main__":
    test_clean_momentum_is_not_flagged()
    test_same_bar_leak_is_detected()
    test_string_and_numeric_ppy_agree()
    print("all smell-test checks passed")
