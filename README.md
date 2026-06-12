# Backtest Smell Test

A single-file, dependency-light (`numpy` + `pandas`) tool that runs the **one
check** most likely to expose a fake backtest: the **execution-delay scan** for
lookahead bias.

Lookahead bias is the #1 reason a beautiful backtest dies in live trading. It's
almost never an obvious `shift(-1)` — it hides in swing highs computed over the
whole series, global z-scores, and same-bar fills. And you can't see it in the
equity curve, because a leak makes **every** metric look *better*, not worse.

The one check that catches it: delay your fills by 0, 1, 2, 3 bars and watch the
Sharpe. A real edge decays **smoothly**. A leak **falls off a cliff** the moment
it can no longer trade on the signal bar itself.

![Delay-scan signature: an honest edge bends, a leak falls off a cliff](proof_delay_scan.png)

The chart above is real output from `python backtest_smell_test.py`: left, an
honest momentum strategy (Sharpe bends gently, 1.23 → 1.36 → 1.11). Right, the
*same idea* with one leaked line — same-bar Sharpe is an absurd 20.66, then it
collapses to −0.17 the instant you delay execution by one bar. You'd never catch
that 20.66 by eye, because the leak made every metric look *better*.

## Usage

```bash
pip install numpy pandas
python backtest_smell_test.py        # built-in demo: clean vs leaked
```

On your own strategy (pass a position/weight series and the asset returns):

```python
from backtest_smell_test import smell_test

smell_test(weights, asset_returns, periods_per_year="daily")
```

Example output on a strategy with a hidden same-bar leak:

```
========================================================
  BACKTEST SMELL TEST  -  execution-delay scan
========================================================
  delay +0   Sharpe  20.66  ...  <- same-bar (optimistic)
  delay +1   Sharpe  -0.17       <- tradable baseline
  delay +2   Sharpe  -0.23
  delay +3   Sharpe  -1.38
--------------------------------------------------------
  cliff drop (delay 0 -> 1): +101%
  VERDICT: LOOKAHEAD DETECTED
========================================================
```

A clean momentum strategy, by contrast, decays smoothly (1.23 -> 1.36 -> 1.22 ->
1.11) and is **not** flagged.

## Verdicts

- **LIKELY CLEAN** — Sharpe decays smoothly as you delay execution.
- **SUSPICIOUS** — a noticeable drop between delay 0 and 1.
- **LOOKAHEAD DETECTED** — Sharpe collapses the instant you delay. Your edge
  needs same-bar execution it won't have live.

## Tests

```bash
python test_smell_test.py    # clean->clean, leak->detected, ppy parity
```

## Why only one check?

Lookahead is one of **three** killers of live trading. The other two are
**overfitting** (a Sharpe of 2.0 after 1,000 configs is not a Sharpe of 2.0
after 1 — you need the Deflated Sharpe Ratio and PBO/CSCV) and **fantasy fills**
(costs that quietly erase paper PnL — you need a break-even analysis).

If you want all three run for you — plus walk-forward out-of-sample testing and a
one-line **GO / CAUTION / NO-GO** report — there's a full kit:
**[Quant Strategy Validation Kit](https://924499172462.gumroad.com/l/quant-validation-kit)**.

This free tool stands on its own, though. Use it, fork it, and tell me what other
backtest traps you'd add.

## License

MIT. A diagnostic tool, not financial advice. Trading involves risk of loss.
