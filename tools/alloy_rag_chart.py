import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

NAVY, ORANGE, GRAY, INK, MUTED, GRID = "#1b365d", "#c4622d", "#6b7380", "#1f2328", "#5b6470", "#e6e8eb"
rows = [  # label, accuracy, low, high, kind  (test split, results/test-compare.txt and README)
    ("Closed book (no search)", 9.7, 0.0, 21.3, "base"),
    ("Dense search", 61.1, 41.4, 79.7, "base"),
    ("Hybrid (BM25 + dense)", 74.3, 49.7, 94.0, "base"),
    ("BM25", 76.6, 56.3, 92.8, "base"),
    ("Hybrid, fixed windows", 79.4, 61.5, 90.5, "base"),
    ("Hybrid + chunk contexts", 91.4, 76.8, 97.4, "hi"),
    ("Agent, up to 5 searches", 93.1, 83.3, 98.1, "base"),
    ("v2 retrieval", 93.1, 80.0, 98.5, "base"),
    ("Whole paper given (ceiling)", 96.6, 85.4, 100.0, "ref"),
]
plt.rcParams.update({"font.size": 15, "axes.edgecolor": "#c9ced4", "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": INK})
fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=125)
fig.patch.set_facecolor("white")
fig.subplots_adjust(left=0.25, right=0.975, top=0.80, bottom=0.11)
n = len(rows)
for i, (label, acc, lo, hi, kind) in enumerate(rows):
    y = n - 1 - i
    color = {"base": NAVY, "hi": ORANGE, "ref": GRAY}[kind]
    if kind == "hi":
        ax.axhspan(y - 0.42, y + 0.42, color=ORANGE, alpha=0.09, lw=0, zorder=0)
    ax.plot([lo, hi], [y, y], color=color, lw=2, solid_capstyle="round", alpha=0.55, zorder=2)
    for x in (lo, hi):
        ax.plot([x, x], [y - 0.13, y + 0.13], color=color, lw=2, alpha=0.55, zorder=2)
    ax.scatter([acc], [y], s=150, color=color, edgecolor="white", linewidth=2, zorder=3)
    ax.text(hi + 1.6, y, f"{acc:.1f}%", va="center", ha="left", color=INK,
            fontsize=15, fontweight="bold" if kind == "hi" else "normal")
ax.set_yticks(range(n))
ax.set_yticklabels([r[0] for r in rows][::-1])
for tick, (_, _, _, _, kind) in zip(ax.get_yticklabels(), rows[::-1]):
    if kind == "hi":
        tick.set_fontweight("bold"); tick.set_color(ORANGE)
    elif kind == "ref":
        tick.set_color(GRAY)
ax.set_xlim(0, 110)
ax.set_xticks(range(0, 101, 20))
ax.set_xticklabels([f"{t}%" for t in range(0, 101, 20)])
ax.set_ylim(-0.6, n - 0.4)
ax.xaxis.grid(True, color=GRID, lw=1); ax.set_axisbelow(True)
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.tick_params(axis="y", length=0, pad=10)
ax.set_xlabel("Accuracy on 190 test questions from 13 held-out papers", fontsize=14)
fig.text(0.02, 0.94, "Finding the right passage is the hard part", fontsize=22, color=INK, fontweight="bold")
fig.text(0.02, 0.875, "Dots: test accuracy. Lines: 95% interval over papers. The system searches 169 papers.",
         fontsize=14, color=MUTED)
fig.text(0.02, 0.835, "Largest gain: one LLM-written context sentence per chunk, 74 → 91%. "
         "By my pre-registered rule, even that is not a clear win.", fontsize=14, color=MUTED)
fig.savefig("assets/alloy-rag-test.png", dpi=125, facecolor="white")
print("ok")
