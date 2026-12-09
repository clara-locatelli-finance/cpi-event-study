"""Charts saved to results/figures."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BEFORE, AFTER = "#4C72B0", "#DD8452"


def _save(fig, path):
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def scatter_surprise(panel, asset, surprise_col, regime_break, unit, path):
    cut = pd.Timestamp(regime_break)
    fig, ax = plt.subplots(figsize=(7, 5))
    for mask, color, label in [
        (panel["release_date"] < cut, BEFORE, f"Before {cut.year}"),
        (panel["release_date"] >= cut, AFTER, f"{cut.year} onwards"),
    ]:
        data = panel.loc[mask, [surprise_col, asset]].dropna()
        if len(data) < 3:
            continue
        ax.scatter(data[surprise_col], data[asset], s=22, alpha=0.75, color=color, label=label)
        slope, intercept = np.polyfit(data[surprise_col], data[asset], 1)
        xs = np.linspace(data[surprise_col].min(), data[surprise_col].max(), 50)
        ax.plot(xs, intercept + slope * xs, color=color, linewidth=2)
    ax.axhline(0, color="grey", linewidth=0.8)
    ax.axvline(0, color="grey", linewidth=0.8)
    ax.set_xlabel("Core CPI surprise (pp, model-based proxy)")
    ax.set_ylabel(f"{asset} change on release day ({unit})")
    ax.set_title(f"{asset} reaction to core CPI surprises")
    ax.legend(frameon=False)
    _save(fig, path)


def abs_move_bars(comparison, path):
    data = comparison.pivot(index="asset", columns="sample", values="ratio")
    fig, ax = plt.subplots(figsize=(8, 4.5))
    data.plot.bar(ax=ax, width=0.8)
    ax.axhline(1, color="grey", linewidth=1, linestyle="--")
    ax.set_ylabel("Mean |move| on CPI days / other days")
    ax.set_xlabel("")
    ax.set_title("How much bigger are moves on CPI release days?")
    ax.legend(frameon=False)
    plt.setp(ax.get_xticklabels(), rotation=0)
    _save(fig, path)


def rolling_beta_chart(rolling, asset, unit, window, path):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(rolling["release_date"], rolling["beta"], color=AFTER, linewidth=2)
    ax.axhline(0, color="grey", linewidth=0.8)
    ax.set_ylabel(f"{unit} per +0.1pp surprise")
    ax.set_title(f"Rolling {window}-release sensitivity of {asset} to core CPI surprises")
    _save(fig, path)


def surprise_history(events, surprise_col, path):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    data = events.dropna(subset=[surprise_col])
    colors = np.where(data[surprise_col] >= 0, AFTER, BEFORE)
    ax.bar(data["release_date"], data[surprise_col], width=20, color=colors)
    ax.axhline(0, color="grey", linewidth=0.8)
    ax.set_ylabel("pp of MoM core CPI")
    ax.set_title("Core CPI surprises (actual first print minus AR(1) forecast)")
    _save(fig, path)
