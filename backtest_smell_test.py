#!/usr/bin/env python3
"""
backtest_smell_test.py  —  the 60-second lookahead smell test  (FREE)

One of the three killers of live trading is LOOKAHEAD BIAS: your backtest quietly
uses information it would not have had in real time. You cannot see it in the
equity curve — a leak makes EVERY metric look better, not worse.

This free single-file tool runs the one check that catches it: the
execution-delay scan. Delay your fills by 0,1,2,3 bars. A real edge decays
*smoothly*. A leak *falls off a cliff* the moment it can't trade on the signal
bar. If your Sharpe collapses between delay 0 and 1, your edge is a mirage.

  pip install numpy pandas      # the only dependencies
  python backtest_smell_test.py # runs a built-in demo (clean vs leaked)

Use on your own strategy:
  from backtest_smell_test import smell_test
  smell_test(weights, asset_returns, periods_per_year=252)   # daily

This is 1 of the 5 checks in the full Quant Strategy Validation Kit
(adds Deflated Sharpe + PBO/CSCV overfitting tests, walk-forward OOS,
break-even cost analysis, and a one-line GO/NO-GO report):
  https://924499172462.gumroad.com/l/quant-validation-kit/LAUNCH

MIT-licensed. A diagnostic tool, not financial advice.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

LINK = "https://924499172462.gumroad.com/l/quant-validation-kit/LAUNCH"
_PPY = {"daily": 252, "weekly": 52, "monthly": 12, "hourly": 252 * 6.5}


def _resolve_ppy(periods_per_year) -> float:
    if isinstance(periods_per_year, str):
        try:
            return float(_PPY[periods_per_year.lower()])
        except KeyError:
            raise ValueError("periods_per_year must be a number or one of %s"
                             % sorted(_PPY))
    return float(periods_per_year)


def _sharpe(returns: pd.Series, ppy: float) -> float:
    r = pd.Series(returns).dropna()
    sd = r.std(ddof=1)
    if sd == 0 or len(r) < 2:
        return float("nan")
    return float(r.mean() / sd * np.sqrt(ppy))


def _strategy_returns(weights: pd.Series, asset_returns: pd.Series,
                      delay: int) -> pd.Series:
    """Position held with `delay` bars between signal and execution."""
    w = pd.Series(weights).astype(float).reset_index(drop=True)
    r = pd.Series(asset_returns).astype(float).reset_index(drop=True)
    n = min(len(w), len(r))
    w, r = w.iloc[:n], r.iloc[:n]
    # delay d: act on the signal d bars after it is known.
    return (w.shift(delay) * r).dropna()


def smell_test(weights, asset_returns, periods_per_year=252, *,
               delays=(0, 1, 2, 3), verbose=True) -> dict:
    """Run the execution-delay scan and classify CLEAN / SUSPICIOUS / LOOKAHEAD."""
    ppy = _resolve_ppy(periods_per_year)
    scan = {d: _sharpe(_strategy_returns(weights, asset_returns, d), ppy)
            for d in delays}
    sr0, sr1 = scan.get(0, float("nan")), scan.get(1, float("nan"))
    eps = 1e-9
    cliff = (sr0 - sr1) / (abs(sr0) + eps)
    if np.isnan(sr1):
        verdict = "INSUFFICIENT DATA"
    elif sr0 > 0.5 and sr1 <= max(0.0, 0.25 * sr0):
        verdict = "LOOKAHEAD DETECTED"
    elif cliff > 0.5:
        verdict = "SUSPICIOUS"
    else:
        verdict = "LIKELY CLEAN"

    if verbose:
        print("\n" + "=" * 56)
        print("  BACKTEST SMELL TEST  -  execution-delay scan")
        print("=" * 56)
        for d in delays:
            bar = "#" * max(0, int((scan[d] if not np.isnan(scan[d]) else 0) * 8))
            tag = " <- same-bar (optimistic)" if d == 0 else (
                " <- tradable baseline" if d == 1 else "")
            print("  delay +%d   Sharpe %6.2f  %s%s" % (d, scan[d], bar, tag))
        print("-" * 56)
        print("  cliff drop (delay 0 -> 1): %+.0f%%" % (cliff * 100))
        print("  VERDICT: %s" % verdict)
        print("=" * 56)
        if verdict != "LIKELY CLEAN":
            print("  A leak makes every metric look BETTER. The delay scan is the")
            print("  one check that exposes it. This is 1 of 5 checks in the full kit")
            print("  (Deflated Sharpe + PBO, walk-forward, break-even cost):")
            print("  " + LINK)
        else:
            print("  Clean on lookahead. But overfitting & fantasy fills are the")
            print("  other two killers — the full kit checks all three + GO/NO-GO:")
            print("  " + LINK)
        print("")
    return {"scan": scan, "cliff_0_to_1": cliff, "verdict": verdict}


def _demo():
    rng = np.random.RandomState(7)
    n = 2000

    # --- honest edge: a slow, persistent drift momentum can actually ride ---
    mu = np.zeros(n)
    for t in range(1, n):
        mu[t] = 0.95 * mu[t - 1] + rng.normal(0.0, 0.0008)   # AR(1), ~20-bar memory
    edge_rets = pd.Series(mu + rng.normal(0.0, 0.01, n))
    clean_w = np.sign(edge_rets.rolling(10).mean().shift(1)).fillna(0.0)

    # --- a leaking strategy: NO real edge, just a same-bar peek at the sign ---
    noise_rets = pd.Series(rng.normal(0.0002, 0.01, n))
    leaked_w = np.sign(noise_rets).fillna(0.0)               # uses r[t] to trade r[t]

    print("\n########## DEMO 1: an honest momentum strategy ##########")
    smell_test(clean_w, edge_rets, "daily")
    print("\n########## DEMO 2: a strategy with a hidden leak ##########")
    smell_test(leaked_w, noise_rets, "daily")
    print("Run smell_test(your_weights, your_returns) on your own strategy.")


if __name__ == "__main__":
    _demo()
