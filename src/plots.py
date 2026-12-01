"""Charts. Sentiment always uses the same colors: red / gray / blue (colorblind-safe)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

from src.config import LABELS

COLORS = {"negative": "#ec4647", "neutral": "#898781", "positive": "#257de0"}
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
BLUES = LinearSegmentedColormap.from_list("blues", ["#ffffff", "#84b9f3", "#0e3d7e"])

plt.rcParams.update({
    "font.size": 10, "text.color": INK, "axes.labelcolor": MUTED,
    "xtick.color": MUTED, "ytick.color": INK, "axes.edgecolor": GRID,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left",
})


def _save(fig, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  wrote {path.name}")


def stacked_distribution(table, title, path):
    """table: rows = methods, columns = LABELS, values = counts."""
    share = table[LABELS].div(table[LABELS].sum(axis=1), axis=0) * 100
    fig, ax = plt.subplots(figsize=(8, 1.4 + 0.6 * len(share)))
    left = [0.0] * len(share)
    for label in LABELS:
        bars = ax.barh(share.index, share[label], left=left, height=0.55,
                       color=COLORS[label], edgecolor="white", linewidth=2, label=label)
        ax.bar_label(bars, [f"{v:.0f}%" if v >= 6 else "" for v in share[label]],
                     label_type="center", color="white", fontweight="bold")
        left = [a + b for a, b in zip(left, share[label])]
    ax.invert_yaxis()
    ax.set(xlim=(0, 100), xlabel="Share of comments (%)")
    ax.set_title(title, pad=30)
    ax.spines[["left", "bottom"]].set_visible(False)
    ax.tick_params(length=0)
    ax.legend(ncol=3, loc="lower left", bbox_to_anchor=(0, 1), frameon=False, borderaxespad=0.2)
    _save(fig, path)


def histograms(scores, path):
    """scores: one column of polarity scores per lexicon (separate x scales)."""
    fig, axes = plt.subplots(1, scores.shape[1], figsize=(12, 3.4), layout="constrained")
    for ax, name in zip(axes, scores):
        ax.hist(scores[name], bins=20, color=COLORS["positive"], edgecolor="white")
        ax.axvline(0, color=MUTED, linewidth=1, linestyle="--")
        ax.set(title=name, xlabel="Polarity score")
        ax.grid(axis="y", color=GRID)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("Comments")
    _save(fig, path)


def heatmap(ax, values, rows, cols, text, vmax=1):
    ax.imshow(values, cmap=BLUES, vmin=0, vmax=vmax)
    ax.set_xticks(range(len(cols)), cols)
    ax.set_yticks(range(len(rows)), rows)
    ax.tick_params(length=0)
    ax.spines[:].set_visible(False)
    for i in range(len(rows)):
        for j in range(len(cols)):
            ax.text(j, i, text[i][j], ha="center", va="center",
                    color="white" if values[i][j] > 0.55 * vmax else INK)


def agreement_heatmap(matrix, path):
    fig, ax = plt.subplots(figsize=(4.6, 4.2))
    values = matrix.to_numpy()
    heatmap(ax, values, list(matrix.index), list(matrix.columns),
            [[f"{v:.0%}" for v in row] for row in values])
    ax.set_title("How often lexicons give the same label")
    _save(fig, path)


def confusion_matrices(matrices, path):
    """matrices: {model name: 3x3 counts}. Color = share of each true class."""
    fig, axes = plt.subplots(1, len(matrices), figsize=(5 * len(matrices), 4.4),
                             layout="constrained", squeeze=False)
    for ax, (name, counts) in zip(axes[0], matrices.items()):
        share = counts / counts.sum(axis=1, keepdims=True).clip(min=1)
        heatmap(ax, share, LABELS, LABELS,
                [[f"{c}\n({s:.0%})" for c, s in zip(cr, sr)] for cr, sr in zip(counts, share)])
        ax.set(title=name, xlabel="Predicted", ylabel="True (human label)")
    _save(fig, path)


def f1_bars(table, path):
    """table: index = method, columns macro_f1, ci_low, ci_high; best first."""
    fig, ax = plt.subplots(figsize=(8, 1.4 + 0.5 * len(table)))
    errors = [(table.macro_f1 - table.ci_low).clip(lower=0), (table.ci_high - table.macro_f1).clip(lower=0)]
    ax.barh(table.index, table.macro_f1, height=0.5, color=COLORS["positive"],
            xerr=errors, error_kw={"ecolor": INK, "capsize": 3, "linewidth": 1})
    for y, (value, high) in enumerate(zip(table.macro_f1, table.ci_high)):
        ax.text(max(value, high) + 0.015, y, f"{value:.2f}", va="center")
    ax.invert_yaxis()
    ax.set(xlim=(0, 1.1), xlabel="Macro F1 on the same test comments (line = 95% interval)",
           title="Method comparison")
    ax.grid(axis="x", color=GRID)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    _save(fig, path)
