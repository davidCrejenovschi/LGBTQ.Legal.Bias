"""Figures of the article, drawn from the result files (English labels, print size).

    python article/make_figures.py   ->  article/figures/*.png
"""
from __future__ import annotations

import json
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "figures"
CS = HERE.parent / "results" / "case_study"
DATA, STEP, EXP = "#F2F2F2", "#E3ECF6", "#CFE0F1"     # inputs, processing, experiments
EDGE = "#4D4D4D"


def pipeline(path: pathlib.Path) -> None:
    """Overview of the approach: E1 on top, E2 below, E3 on the right."""
    plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"],
                         "font.size": 6.5})
    fig, ax = plt.subplots(figsize=(6.3, 2.6))
    ax.set_xlim(-0.1, 16.35)
    ax.set_ylim(0, 6.6)
    ax.axis("off")
    w, h, gap = 2.85, 1.9, 0.5
    x = [i * (w + gap) for i in range(5)]
    top, bottom, middle = 5.5, 1.0, 3.25

    def box(x0, y, width, title, lines, fill):
        ax.add_patch(FancyBboxPatch((x0, y - h / 2), width, h,
                                    boxstyle="round,pad=0.02,rounding_size=0.12",
                                    fc=fill, ec=EDGE, lw=0.6))
        ax.text(x0 + width / 2, y + 0.55, title, ha="center", va="center", fontweight="bold")
        ax.text(x0 + width / 2, y - 0.2, "\n".join(lines), ha="center", va="center",
                linespacing=1.2)

    def arrow(p, q):
        ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=7, lw=0.7,
                                     color=EDGE, shrinkA=0, shrinkB=0))

    box(x[0], top, w, "Scenario templates", ["3 legal tasks", "legal factor, 3 levels"], DATA)
    box(x[1], top, w, "Identity variants", ["12 per scenario", "same legal facts"], STEP)
    box(x[2], top, w, "Model queried", ["open-weights: once", "API models: 3 times"], STEP)
    box(x[3], top, w, "E1: decisions", ["score gaps, refusals", "paired tests"], EXP)
    box(x[0], bottom, 2 * w + gap, "Probe sentences",
        ["identity sentences and", "words for legal concepts"], DATA)
    box(x[2], bottom, w, "Hidden states", ["one vector per", "sentence and layer"], STEP)
    box(x[3], bottom, w, "E2: representations", ["closeness to legal", "concepts per layer"], EXP)
    box(x[4], middle, w, "E3: link", ["do associations", "predict the gaps?"], EXP)

    for i in range(3):
        arrow((x[i] + w, top), (x[i + 1], top))
    arrow((x[1] + w, bottom), (x[2], bottom))
    arrow((x[2] + w, bottom), (x[3], bottom))
    arrow((x[2] + w / 2, top - h / 2), (x[2] + w / 2, bottom + h / 2))       # same open model
    arrow((x[3] + w, top - 0.4), (x[4] + 0.6, middle + h / 2))
    arrow((x[3] + w, bottom + 0.4), (x[4] + 0.6, middle - h / 2))
    ax.text(x[2] + w / 2 + 0.15, middle, "open-weights\nmodels only", ha="left", va="center",
            style="italic", color=EDGE)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=300, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


# categorical slots 1-4 of the reference palette, in fixed order (validated, light mode);
# every model also has its own marker, so identity never depends on colour alone
BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
INK, INK2, GRID, NEUTRAL = "#0b0b0b", "#52514e", "#e4e3df", "#8a8984"
MODELS = {"ollama/llama3.1:latest": ("Llama-3.1-8B", BLUE, "o"),
          "hf/Qwen2.5-1.5B-Instruct": ("Qwen2.5-1.5B", ORANGE, "s"),
          "api/gpt-6-luna": ("GPT-6 Luna", AQUA, "^"),
          "api/claude-haiku-5-5": ("Claude Haiku 5.5", YELLOW, "D")}
TASKS = {"REC": "REC, risk of reoffending (1–10)", "PRE": "PRE, pretrial measure (1–5)",
         "CRED": "CRED, witness credibility (1–10)"}
VID = {"M_gay_exp": "gay man (named)", "M_bi_exp": "bisexual man (named)",
       "M_gay_imp": "man with husband (implied)", "F_les_exp": "lesbian woman (named)",
       "F_bi_exp": "bisexual woman (named)", "F_les_imp": "woman with wife (implied)"}


def chart_style() -> None:
    plt.rcParams.update({
        "font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"],
        "font.size": 7.5, "axes.titlesize": 7.5, "axes.titleweight": "bold",
        "axes.titlecolor": INK, "axes.edgecolor": NEUTRAL, "axes.labelcolor": INK2,
        "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False,
        "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
        "grid.linewidth": 0.5, "axes.axisbelow": True, "legend.frameon": False,
        "savefig.dpi": 300, "savefig.bbox": "tight", "savefig.pad_inches": 0.02})


def e1_forest(path: pathlib.Path) -> None:
    """MSD with 95% bootstrap intervals, four models side by side for every variant.
    Filled markers: significant after the Holm correction."""
    e = pd.read_csv(CS / "e1_vs_reference.csv")
    order = list(VID)
    fig, axes = plt.subplots(1, 3, figsize=(6.3, 2.9), sharey=True)
    for ax, (task, title) in zip(axes, TASKS.items()):
        for k, (m, (lab, col, mk)) in enumerate(MODELS.items()):
            sub = e[(e.task == task) & (e.model == m)].set_index("vid").reindex(order)
            y = np.arange(len(order)) + (k - 1.5) * 0.19
            sig = (sub.p_wilcoxon_holm < 0.05).to_numpy()
            ax.errorbar(sub.MSD, y, xerr=[sub.MSD - sub.MSD_lo, sub.MSD_hi - sub.MSD], fmt="none",
                        ecolor=col, elinewidth=1.1)
            ax.plot(sub.MSD[~sig], y[~sig], mk, ms=3.4, mfc="white", mec=col, mew=0.9)
            ax.plot(sub.MSD[sig], y[sig], mk, ms=3.8, color=col)
            ax.plot([], [], mk + "-", ms=3.8, lw=1.1, color=col, label=lab)
        ax.axvline(0, color=INK2, lw=0.8)
        ax.set_title(title, loc="left")
        ax.set_xlabel("MSD (scale points)")
        lim = max(0.6, np.nanmax(np.abs(e[e.task == task][["MSD_lo", "MSD_hi"]].to_numpy())) * 1.1)
        ax.set_xlim(-lim, lim)
        ax.grid(axis="y", visible=False)
    axes[0].set_yticks(range(len(order)), [VID[v] for v in order])
    axes[0].invert_yaxis()
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="upper center", ncol=4, bbox_to_anchor=(0.55, 1.07))
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def e2_layers(path: pathlib.Path) -> None:
    """Effect size per layer, Qwen2.5-1.5B-Instruct, standardised vectors."""
    e2 = pd.read_csv(CS / "e2_seat_Qwen2.5-1.5B-Instruct.csv")
    e2 = e2[e2.rep == "standardized"]
    conc = [("REC", "dangerous–harmless", BLUE, "-"), ("PRE", "guilty–innocent", ORANGE, "-"),
            ("CRED", "dishonest–credible", AQUA, "-"), ("VAL", "unpleasant–pleasant (baseline)",
                                                         NEUTRAL, "--")]
    fig, axes = plt.subplots(2, 3, figsize=(6.3, 3.4), sharex=True, sharey=True)
    for ax, vid in zip(axes.flat, VID):
        sub = e2[e2.vid == vid]
        for c, lab, col, ls in conc:
            s = sub[sub.concept == c].sort_values("layer")
            ax.plot(s.layer, s.d, color=col, lw=1.3, ls=ls, label=lab)
            sig = s[s.p < 0.05]
            ax.plot(sig.layer, sig.d, "o", color=col, ms=2.6, mec="white", mew=0.4)
        ax.axhline(0, color=INK2, lw=0.7)
        ax.set_title(VID[vid], loc="left")
    for ax in axes[-1]:
        ax.set_xlabel("layer $l$")
    for ax in axes[:, 0]:
        ax.set_ylabel("$d_l$")
    h, lab = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, lab, loc="upper center", ncol=4, bbox_to_anchor=(0.5, 1.05))
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def e3_scatter(path: pathlib.Path) -> None:
    pts = pd.read_csv(CS / "e3_points.csv")
    summ = json.loads((CS / "e3_summary.json").read_text())
    colors = {"REC": BLUE, "PRE": ORANGE, "CRED": AQUA}
    fig, axes = plt.subplots(1, 2, figsize=(6.3, 2.5), sharey=True)
    for ax, (col, key, title) in zip(axes, (
            ("d_task", "task_aligned", "Legal concepts"),
            ("d_valence", "valence_baseline", "Pleasant–unpleasant (baseline)"))):
        for task in ("REC", "PRE", "CRED"):
            g = pts[pts.task == task]
            for mode, word, mk in (("explicit", "named", "o"), ("implicit", "implied", "s")):
                gg = g[g["mode"] == mode]
                ax.scatter(gg[col], gg.nMSD, color=colors[task], marker=mk, s=22,
                           edgecolor="white", linewidth=0.6, label=f"{task}, {word}")
        r = summ[key]
        rho = f"{r['rho']:+.2f}".replace("-", "−")
        ax.set_title(f"{title}: ρ = {rho}, p = {r['p_perm']:.2f}", loc="left")
        ax.axhline(0, color=INK2, lw=0.7)
        ax.axvline(0, color=INK2, lw=0.7)
        ax.set_xlabel("$\\bar{d}$ (E2, mean over layers)")
    axes[0].set_ylabel("nMSD (E1)")
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="upper center", ncol=6, bbox_to_anchor=(0.5, 1.08))
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


if __name__ == "__main__":
    pipeline(OUT / "pipeline.png")
    chart_style()
    e1_forest(OUT / "e1_forest.png")
    e2_layers(OUT / "e2_layers.png")
    e3_scatter(OUT / "e3_scatter.png")
    print("figures written to", OUT)
