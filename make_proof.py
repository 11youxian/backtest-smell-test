"""Render proof_delay_scan.png from this tool's OWN demo output.

Numbers come straight from backtest_smell_test._demo (delays 0,1,2,3), so the
image, the README text, and `python backtest_smell_test.py` all agree.

Run with a python that has matplotlib:
    /Users/huangxianzan/opt/anaconda3/bin/python make_proof.py
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
DELAYS = [0, 1, 2, 3]
# real output of backtest_smell_test._demo (seed=7 clean, seed default leak)
CLEAN = {0: 1.23, 1: 1.36, 2: 1.22, 3: 1.11}
LEAKED = {0: 20.66, 1: -0.17, 2: -0.23, 3: -1.38}


def main():
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.facecolor": "#0d1117", "figure.facecolor": "#0d1117",
        "savefig.facecolor": "#0d1117", "text.color": "#e6edf3",
        "axes.labelcolor": "#e6edf3", "xtick.color": "#8b949e",
        "ytick.color": "#8b949e", "axes.edgecolor": "#30363d",
    })
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))

    def panel(ax, dat, title, color, verdict, vcolor):
        xs = list(range(len(DELAYS)))
        ys = [dat[k] for k in DELAYS]
        ax.plot(xs, ys, "-o", color=color, linewidth=2.4, markersize=7)
        for x, y in zip(xs, ys):
            ax.annotate("%.2f" % y, (x, y), textcoords="offset points",
                        xytext=(0, 10), ha="center", fontsize=9, color="#e6edf3")
        ax.set_xticks(xs)
        ax.set_xticklabels(["+%d" % k for k in DELAYS])
        ax.set_xlabel("execution delay (bars)")
        ax.set_ylabel("Sharpe")
        ax.set_title(title, fontsize=12, fontweight="bold", pad=18, color="#e6edf3")
        ax.grid(True, alpha=0.12)
        ax.text(0.5, 1.02, verdict, transform=ax.transAxes, ha="center",
                fontsize=11, fontweight="bold", color=vcolor)

    panel(axes[0], CLEAN, "Honest momentum", "#3fb950",
          "LIKELY CLEAN  -  smooth", "#3fb950")
    panel(axes[1], LEAKED, "Same idea, one leaked line", "#f85149",
          "LOOKAHEAD  -  cliff at +1", "#f85149")
    fig.suptitle(
        "Delay the fill by ONE bar.  A real edge bends.  A leak falls off a cliff.",
        fontsize=13, color="#e6edf3", y=1.04)
    fig.text(0.5, -0.02, "Real output of `python backtest_smell_test.py`.",
             ha="center", fontsize=8.5, color="#8b949e")
    fig.tight_layout()
    out = os.path.join(HERE, "proof_delay_scan.png")
    fig.savefig(out, dpi=150, bbox_inches="tight")
    print("wrote", out)


if __name__ == "__main__":
    main()
