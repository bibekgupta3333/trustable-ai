"""Publication figures for the user study.

Called from analyze.py (``make_figures``) after all statistics are computed. This module
only *reads* the computed results (the ``results`` dict that becomes results.json) and the
cell / trial data frames; it never changes any statistic. The few quantities computed here
(Wilson CIs for the process figure, a bootstrap CI for the overreliance means, KDEs) are for
display only and use their own RNG, so they do not disturb the analysis RNG stream.

Style targets a single-column LaTeX ``article`` (12 pt, Computer Modern, 6.5 in text width):
serif CM-like fonts, ~9 pt text at final size, Okabe-Ito colours with one fixed colour per
condition, light horizontal gridlines only, vector PDF (Type 42 fonts) + 200 dpi PNG.
Figures are saved at their exact final size (no bbox cropping), so include them at the width
given in report/figures/MANIFEST.md without further scaling.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from matplotlib.transforms import ScaledTranslation  # noqa: E402
from matplotlib.ticker import FixedLocator, NullLocator, FuncFormatter  # noqa: E402

CONDS = ["A", "B", "C", "D"]
CNAME = {"A": "Label only", "B": "Static reason", "C": "Interactive Why?", "D": "Counterfactual"}
# Okabe-Ito, one fixed colour per condition in every figure
COLORS = {"A": "#E69F00", "B": "#0072B2", "C": "#009E73", "D": "#CC79A7"}
NEUTRAL = "#4D4D4D"
VERMILION = "#D55E00"
GRID = "0.88"

FULL_W = 6.3  # in; \linewidth of a 6.5 in text block, minus a hair
ND = r"$\endash$"  # en dash (cmr10 has no U+2013 outside mathtext)

PNG_DPI = 200


# --------------------------------------------------------------------------
# Style
# --------------------------------------------------------------------------
def _pick_serif():
    have = {f.name for f in font_manager.fontManager.ttflist}
    for name in ["CMU Serif", "Computer Modern Roman", "Latin Modern Roman", "cmr10"]:
        if name in have:
            return name
    return "DejaVu Serif"


SERIF = None
# Overridable by a caller (e.g. paper_figures.py): body-font name and the word for the IV levels.
SERIF_OVERRIDE = None
MATH_FONTSET = "cm"
PDF_FONTTYPE = 42
TERM = "condition"


def style():
    global SERIF
    SERIF = SERIF_OVERRIDE or _pick_serif()
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": [SERIF, "CMU Serif", "Computer Modern Roman", "DejaVu Serif"],
        "mathtext.fontset": MATH_FONTSET,
        "axes.unicode_minus": False,
        "axes.formatter.use_mathtext": True,
        "font.size": 9, "axes.titlesize": 9.5, "axes.labelsize": 9,
        "xtick.labelsize": 8.5, "ytick.labelsize": 8.5, "legend.fontsize": 8.5,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.linewidth": 0.6, "axes.edgecolor": "0.25", "axes.labelcolor": "0.1",
        "xtick.color": "0.25", "ytick.color": "0.25", "xtick.labelcolor": "0.1", "ytick.labelcolor": "0.1",
        "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.major.size": 2.5, "ytick.major.size": 2.5,
        "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.5,
        "axes.axisbelow": True, "axes.titlepad": 4,
        "legend.frameon": False, "legend.handlelength": 1.2, "legend.handletextpad": 0.4,
        "legend.columnspacing": 1.4,
        "lines.solid_capstyle": "round",
        "pdf.fonttype": PDF_FONTTYPE, "ps.fonttype": PDF_FONTTYPE,
        "savefig.dpi": PNG_DPI, "savefig.bbox": None, "savefig.pad_inches": 0.0,
        "figure.constrained_layout.h_pad": 0.04, "figure.constrained_layout.w_pad": 0.04,
        "figure.constrained_layout.hspace": 0.04, "figure.constrained_layout.wspace": 0.06,
    })


def save(fig, fig_dir: Path, name: str):
    meta = {"Creator": "userstudy/analysis/plots.py", "CreationDate": None}
    fig.savefig(fig_dir / f"{name}.pdf", metadata=meta)
    fig.savefig(fig_dir / f"{name}.png", dpi=PNG_DPI)
    plt.close(fig)


# --------------------------------------------------------------------------
# Small helpers
# --------------------------------------------------------------------------
def fmt_p(p) -> str:
    """APA-style p for figure text, e.g. '$p$ = .151' / '$p$ < .001'."""
    if p is None or not np.isfinite(p):
        return "$p$ n/a"
    if p < 0.001:
        return r"$p\,{<}\,$.001"
    s = f"{p:.3f}"
    return f"$p$ = {s[1:] if s.startswith('0') else s}"


def f2(x, d=2) -> str:
    s = f"{x:.{d}f}"
    return s[1:] if s.startswith("0.") else s


def friedman_str(fr: dict, effect=True) -> str:
    s = rf"Friedman $\chi^2$({fr['df']}) = {fr['chi2']:.2f}, {fmt_p(fr['p'])}"
    if effect:
        s += f", $W$ = {f2(fr['W'], 3)}"
    return s


def cochran_str(cq: dict) -> str:
    return rf"Cochran's $Q$({cq['df']}) = {cq['Q']:.2f}, {fmt_p(cq['p'])}"


def wide(cell: pd.DataFrame, dv: str, by="condition", levels=CONDS) -> pd.DataFrame:
    return cell.pivot(index="pid", columns=by, values=dv).reindex(columns=levels)


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    den = 1 + z ** 2 / n
    c = (p + z ** 2 / (2 * n)) / den
    h = z * np.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2)) / den
    return (max(0.0, c - h), min(1.0, c + h))


def boot_ci_local(x, rng, nboot=10000):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if len(x) == 0 or np.all(x == x[0]):
        return (float(x[0]), float(x[0])) if len(x) else (np.nan, np.nan)
    m = x[rng.integers(0, len(x), size=(nboot, len(x)))].mean(axis=1)
    return (float(np.quantile(m, 0.025)), float(np.quantile(m, 0.975)))


def jitter(pids, width, seed=7):
    """Deterministic per-participant offsets (same offset in every condition so paired lines
    connect one person); order is shuffled so offsets are not tied to pid."""
    pids = sorted(pids)
    offs = np.linspace(-width, width, len(pids)) if len(pids) > 1 else np.zeros(1)
    np.random.default_rng(seed).shuffle(offs)
    return dict(zip(pids, offs))


def panel_title(ax, letter, name, stat):
    """Panel title '(a) Name' with the test result on a smaller grey line underneath."""
    ax.set_title(f"({letter}) {name}", loc="left", fontsize=9.5, pad=19)
    off = ScaledTranslation(0, 4.0 / 72, ax.figure.dpi_scale_trans)
    ax.text(0, 1, stat, transform=ax.transAxes + off, ha="left", va="bottom", fontsize=8.2,
            color="0.3").set_in_layout(False)  # vertical room comes from the title pad


def condition_key(fig, ncol=4, extra=None, loc="outside upper center"):
    h = [Patch(facecolor=COLORS[c], edgecolor="none", label=f"{c}  {CNAME[c]}") for c in CONDS]
    if extra:
        h += extra
    fig.legend(handles=h, loc=loc, ncol=ncol if not extra else min(len(h), ncol), frameon=False,
               handlelength=0.9, handleheight=0.9, fontsize=8.5, borderaxespad=0.1)


def cond_axis(ax):
    ax.set_xticks(range(len(CONDS)))
    ax.set_xticklabels(CONDS)
    ax.set_xlim(-0.6, len(CONDS) - 0.4)
    ax.tick_params(axis="x", length=0, pad=3)


# --------------------------------------------------------------------------
# Distribution panel: half violin + paired participant points + mean/CI
# --------------------------------------------------------------------------
def half_violin(ax, x, vals, color, lims, log=False, width=0.36):
    v = np.log(vals) if log else np.asarray(vals, float)
    if len(v) < 3 or np.ptp(v) == 0:
        return
    kde = stats.gaussian_kde(v)
    g = np.linspace(v.min(), v.max(), 256)  # cut at the observed range (seaborn cut=0)
    d = kde(g)
    d = d / d.max() * width
    y = np.exp(g) if log else g
    ax.fill_betweenx(y, x - d, x, color=color, alpha=0.30, lw=0, zorder=1)
    ax.plot(x - d, y, color=color, lw=0.7, zorder=1.1)


def dist_panel(ax, cell, dv, desc, ylim, log=False, step=None):
    w = wide(cell, dv).dropna()
    jit = jitter(w.index, 0.075)
    dx = 0.15  # points to the right of the violin spine
    xs = np.arange(len(CONDS))
    for pid, row in w.iterrows():
        ax.plot(xs + dx + jit[pid], row.values, color="0.55", lw=0.45, alpha=0.35, zorder=2)
    for i, c in enumerate(CONDS):
        half_violin(ax, i - 0.03, w[c].values, COLORS[c], ylim, log=log)
        ax.scatter(i + dx + np.array([jit[p] for p in w.index]), w[c].values, s=10, color=COLORS[c],
                   edgecolor="white", linewidth=0.35, zorder=3)
        d = desc[dv][c]
        lo, hi = d["ci95_boot"]
        ax.errorbar(i - 0.03, d["mean"], yerr=[[d["mean"] - lo], [hi - d["mean"]]], fmt="D", ms=4.2,
                    mfc="white", mec="black", mew=0.8, ecolor="black", elinewidth=1.0, capsize=0, zorder=4)
    cond_axis(ax)
    if log:
        ax.set_yscale("log")
        ax.yaxis.set_major_locator(FixedLocator([1, 2, 5, 10, 20, 50, 100, 200]))
        ax.yaxis.set_minor_locator(NullLocator())
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    elif step:
        ax.set_yticks(np.arange(np.ceil(ylim[0] / step) * step, ylim[1] + 1e-9, step))
    ax.set_ylim(*ylim)


def mean_ci_key():
    return [Line2D([], [], marker="D", ls="none", mfc="white", mec="black", mew=0.8, ms=4.2,
                   label="mean, 95% CI")]


def two_panel_dist(cell, desc, omni, spec, fig_dir, name):
    fig, axes = plt.subplots(1, 2, figsize=(FULL_W, 2.85), layout="constrained")
    for ax, letter, (dv, title, ylabel, ylim, log, step) in zip(axes, "ab", spec):
        dist_panel(ax, cell, dv, desc, ylim, log=log, step=step)
        panel_title(ax, letter, title, friedman_str(omni[dv]["friedman"]))
        ax.set_ylabel(ylabel)
    condition_key(fig, ncol=5, extra=mean_ci_key())
    save(fig, fig_dir, name)


# --------------------------------------------------------------------------
# Figures
# --------------------------------------------------------------------------
def fig_reliance(cell, R, N, fig_dir):
    desc, omni = R["descriptives"], R["omnibus"]
    fig, axes = plt.subplots(1, 3, figsize=(FULL_W, 2.75), layout="constrained", sharey=True)
    spec = [("reliance", "Appropriate reliance", friedman_str(omni["reliance"]["friedman"], effect=False)),
            ("wrong_reject", "Wrong-label rejection", cochran_str(omni["wrong_reject"]["cochran"])),
            ("correct_accept", "Correct-label acceptance", cochran_str(omni["correct_accept"]["cochran"]))]
    for ax, letter, (dv, title, stat) in zip(axes, "abc", spec):
        w = wide(cell, dv).dropna()
        for i, c in enumerate(CONDS):
            d = desc[dv][c]
            lo, hi = d["ci95_boot"]
            ax.bar(i, d["mean"], width=0.62, color=COLORS[c], alpha=0.28, lw=0, zorder=1)
            ax.errorbar(i, d["mean"], yerr=[[d["mean"] - lo], [hi - d["mean"]]], fmt="o", ms=5,
                        color=COLORS[c], mec="black", mew=0.6, ecolor="black", elinewidth=1.0, capsize=2.5,
                        capthick=0.8, zorder=4)
            if dv == "reliance":
                # per-participant values (0, .5, 1): stacked dots, one per participant
                vals = w[c].values
                for lev in np.unique(vals):
                    k = int((vals == lev).sum())
                    offs = (np.arange(k) - (k - 1) / 2) * 0.035
                    ax.scatter(i + 0.0 + offs, np.full(k, lev), s=5, color=COLORS[c], edgecolor="none",
                               alpha=0.75, zorder=2)
            else:
                k = int(np.nansum(w[c].values))
                ax.text(i, 1.035, f"{k}/{len(w)}", ha="center", va="bottom", fontsize=8, color="0.15")
        ax.axhline(0.5, color="0.35", lw=0.7, ls=(0, (4, 2.5)), zorder=0.5)
        cond_axis(ax)
        ax.set_ylim(-0.03, 1.13)
        ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: "0" if v == 0 else ("1" if v == 1 else f2(v))))
        panel_title(ax, letter, title, stat)
    axes[1].text(1.5, 0.515, "chance", ha="center", va="bottom", fontsize=8, color="0.3")
    axes[0].set_ylabel("Proportion of trials")
    axes[0].text(-0.45, 1.035, "each dot = 1 participant", ha="left", va="bottom", fontsize=8, color="0.3")
    condition_key(fig, ncol=4)
    save(fig, fig_dir, "fig_reliance")


def fig_overreliance(pp, R, fig_dir, rng):
    wx = R["overall"]["wilcoxon_agree_correct_vs_wrong"]
    fig, ax = plt.subplots(figsize=(3.7, 2.9), layout="constrained")
    a, b = pp["agree_correct"].values, pp["agree_wrong"].values
    LESS, SAME, SAME_LS = "0.35", "0.62", (0, (3, 1.6))  # clearly different greys + dashes for "same"
    pairs = pd.Series(list(zip(a, b))).value_counts()
    nmax = pairs.max()
    for (ya, yb), k in pairs.items():
        col = VERMILION if yb > ya else (LESS if yb < ya else SAME)
        ax.plot([0, 1], [ya, yb], color=col, lw=0.6 + 1.5 * (k - 1) / max(nmax - 1, 1), alpha=0.8,
                ls="-" if yb != ya else SAME_LS, zorder=1.2 if yb != ya else 1, solid_capstyle="butt")
    for x, v in [(0, a), (1, b)]:
        lv, cnt = np.unique(v, return_counts=True)
        ax.scatter(np.full(len(lv), x), lv, s=10 + 9 * cnt, color="white", edgecolor="0.25", lw=0.7, zorder=3)
        for y, k in zip(lv, cnt):
            ax.text(x + (-0.07 if x == 0 else 0.07), y, str(k), ha="right" if x == 0 else "left", va="center",
                    fontsize=8, color="0.3")
    for x, v, col in [(-0.38, a, NEUTRAL), (1.38, b, VERMILION)]:
        m = float(np.mean(v))
        lo, hi = boot_ci_local(v, rng)
        ax.errorbar(x, m, yerr=[[m - lo], [hi - m]], fmt="D", ms=5, mfc=col, mec="black", mew=0.7,
                    ecolor="black", elinewidth=1.0, capsize=2.5, capthick=0.8, zorder=4)
        ax.text(x + (-0.08 if x < 0 else 0.08), m, f2(m), ha="right" if x < 0 else "left", va="center",
                fontsize=8.2)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["AI label correct", "AI label wrong"])
    ax.tick_params(axis="x", length=0)
    ax.set_xlim(-0.75, 1.75)
    ax.set_ylim(-0.06, 1.06)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1])
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: "0" if v == 0 else ("1" if v == 1 else f2(v))))
    ax.set_ylabel("Agreement with AI label\n(proportion per participant)")
    n = wx["n"]
    ax.set_title(f"Wilcoxon $z$ = {wx['z']:.2f}, {fmt_p(wx['p'])}, $r$ = {f2(wx['r'])} ($N$ = {n})",
                 loc="left", fontsize=8.2, color="0.3")
    h = [Line2D([], [], color=VERMILION, lw=1.4, label="agreed more when wrong"),
         Line2D([], [], color=LESS, lw=1.4, label="agreed less when wrong"),
         Line2D([], [], color=SAME, lw=1.4, ls=SAME_LS, label="no change")]
    fig.legend(handles=h, loc="outside upper center", ncol=3, fontsize=8, handlelength=1.3,
               columnspacing=0.7, handletextpad=0.3, borderaxespad=0.1)
    save(fig, fig_dir, "fig_overreliance")


def fig_preference(R, fig_dir):
    pr = R["exit"]["preference"]
    counts = {c: int(pr["counts"][c]) for c in CONDS}
    n = pr["n"]
    order = CONDS  # same A-D order as every other figure
    fig, ax = plt.subplots(figsize=(4.4, 1.95), layout="constrained")
    ys = np.arange(len(order))
    ax.barh(ys, [counts[c] for c in order], color=[COLORS[c] for c in order], height=0.62, lw=0, zorder=2)
    for y, c in zip(ys, order):
        ax.text(counts[c] + 0.2, y, f"{counts[c]} ({100 * counts[c] / n:.0f}%)", va="center", fontsize=8.5)
    ax.set_yticks(ys)
    ax.set_yticklabels([f"{c}  {CNAME[c]}" for c in order])
    ax.invert_yaxis()
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.spines["left"].set_visible(False)
    mx = max(counts.values())
    ax.set_xlim(0, mx + 3)
    ax.set_xticks(np.arange(0, mx + 3, 2))
    ax.set_xlabel(f"Participants preferring the {TERM} ($n$ = {n} of {R['meta']['N']})")
    ax.set_title(rf"Exact multinomial test vs. uniform: {fmt_p(pr['exact_multinomial_p'])}"
                 rf" ($\chi^2$({pr['df']}) = {pr['chi2']:.2f})", loc="left", fontsize=8.2, color="0.3")
    save(fig, fig_dir, "fig_preference")


EFFECT_ROWS = [  # (dv key, test key, label)
    ("reliance", "friedman", "Appropriate reliance"),
    ("wrong_reject", "cochran", "Wrong-label rejection"),
    ("correct_accept", "cochran", "Correct-label acceptance"),
    ("trust", "friedman", "Trust (Jian et al.)"),
    ("fairness", "friedman", "Perceived fairness"),
    ("confidence", "friedman", "Decision confidence"),
    ("rt_s", "friedman", "Decision time"),
    ("rt_s_clean", "friedman", "Decision time, unflagged trials"),
    ("tension", "friedman", "Tension"),
    ("frustration", "friedman", "Frustration (NASA-TLX)"),
]


def fig_effects(R, fig_dir):
    omni, alpha, N = R["omnibus"], R["meta"]["alpha"], R["meta"]["N"]
    rows = []
    for dv, tk, lab in EFFECT_ROWS:
        t = omni[dv][tk]
        es = t["W"] if tk == "friedman" else t["eta_Q"]
        stat = (rf"$\chi^2$({t['df']}) = {t['chi2']:.2f}" if tk == "friedman" else rf"$Q$({t['df']}) = {t['Q']:.2f}")
        crit = stats.chi2.ppf(1 - alpha, t["df"]) / (t["n"] * t["df"])
        rows.append(dict(lab=lab + (f" ($n$ = {t['n']})" if t["n"] != N else ""), tk=tk, es=es, p=t["p"],
                         stat=stat, n=t["n"], crit=crit))
    crit_main = stats.chi2.ppf(1 - alpha, 3) / (N * 3)
    fig, (ax, tx) = plt.subplots(1, 2, figsize=(FULL_W, 3.3), layout="constrained", sharey=True,
                                 gridspec_kw=dict(width_ratios=[1.6, 1.0]))
    ys = np.arange(len(rows))
    xmax = 0.35
    ax.axvspan(crit_main, xmax, color="0.93", lw=0, zorder=0)
    ax.axvline(crit_main, color="0.35", lw=0.8, ls=(0, (4, 2.5)), zorder=1)
    ax.text(crit_main + 0.005, -1.0, r"$p\,{<}\,$.05 if effect" + "\n" + rf"size$\,{{\geq}}\,${f2(crit_main, 3)} ($N$ = {N})",
            ha="left", va="center", fontsize=8, color="0.25", linespacing=1.2)
    for y, r in zip(ys, rows):
        ax.plot([0, r["es"]], [y, y], color="0.75", lw=0.8, zorder=1)
        mk = "o" if r["tk"] == "friedman" else "s"
        ax.scatter(r["es"], y, marker=mk, s=28, color=NEUTRAL, edgecolor="black", lw=0.5, zorder=3)
        if r["n"] != N:  # its own (slightly higher) threshold
            ax.plot([r["crit"]] * 2, [y - 0.3, y + 0.3], color="0.35", lw=0.9, zorder=1)
        tx.text(0.04, y, r["stat"], ha="left", va="center", fontsize=8.5).set_in_layout(False)
        tx.text(0.66, y, fmt_p(r["p"]), ha="left", va="center", fontsize=8.5).set_in_layout(False)
    tx.text(0.04, -1.0, "Statistic", ha="left", va="center", fontsize=8.5, color="0.3").set_in_layout(False)
    tx.text(0.66, -1.0, "$p$ value", ha="left", va="center", fontsize=8.5, color="0.3").set_in_layout(False)
    tx.set_xlim(0, 1)
    tx.axis("off")
    ax.set_yticks(ys)
    ax.set_yticklabels([r["lab"] for r in rows])
    ax.tick_params(axis="y", length=0)
    ax.set_ylim(len(rows) - 0.4, -1.75)
    ax.set_xlim(0, xmax)
    ax.set_xticks(np.arange(0, xmax + 1e-9, 0.05))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: "0" if v == 0 else f2(v)))
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.spines["left"].set_visible(False)
    ax.set_xlabel(r"Effect size: Kendall's $W$ (Friedman) or $\eta^2_Q$ (Cochran's $Q$)")
    h = [Line2D([], [], marker="o", ls="none", color=NEUTRAL, mec="black", mew=0.5, ms=5, label=r"Friedman, $W$"),
         Line2D([], [], marker="s", ls="none", color=NEUTRAL, mec="black", mew=0.5, ms=5,
                label=r"Cochran's $Q$, $\eta^2_Q$"),
         Patch(facecolor="0.93", edgecolor="none", label=rf"significant at $\alpha$ = {f2(alpha)}")]
    for n_sub in sorted({r["n"] for r in rows if r["n"] != N}):
        c_sub = stats.chi2.ppf(1 - alpha, 3) / (n_sub * 3)
        h.append(Line2D([], [], marker="|", ls="none", color="0.35", ms=9, mew=0.9,
                        label=rf"threshold for $n$ = {n_sub} ({f2(c_sub, 3)})"))
    fig.legend(handles=h, loc="outside lower center", ncol=len(h), fontsize=8.2, columnspacing=1.1)
    save(fig, fig_dir, "fig_effects")


def fig_factsheet(trials, R, fig_dir):
    tr = trials.copy()
    wrong = tr[~tr["isAiCorrect"].astype(bool)]
    fs = wrong["factSheetOpened"].fillna(False).astype(bool)
    wC = wrong[wrong["condition"] == "C"]
    why = wC["explanationOpened"].fillna(False).astype(bool)
    proc = R["process"]
    panels = [
        ("a", f"Fact sheet, all {TERM}s", fs, wrong["correct"].astype(bool), proc["fisher_factsheet_wrong_trials"],
         NEUTRAL, "Fact sheet"),
        ("b", f"Why? panel, {TERM} C",
         why, wC["correct"].astype(bool), proc["fisher_why_wrong_trials_C"], COLORS["C"], "Why? panel"),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(FULL_W, 2.9), layout="constrained", sharey=True)
    for ax, (letter, title, opened, correct, fis, col, xlabel) in zip(axes, panels):
        tab = fis["table"]
        for x, flag, key in [(0, True, "opened"), (1, False, "not_opened")]:
            k = int((correct & (opened == flag)).sum())
            n = int((opened == flag).sum())
            # cross-check against the computed Fisher table
            assert k == tab[key]["correct"] and n - k == tab[key]["incorrect"], (key, k, n, tab)
            p = k / n
            lo, hi = wilson(k, n)
            ax.bar(x, p, width=0.55, color=col, alpha=0.85 if flag else 0.3, lw=0, zorder=1)
            ax.errorbar(x, p, yerr=[[p - lo], [hi - p]], fmt="none", ecolor="black", elinewidth=1.0, capsize=3,
                        capthick=0.8, zorder=3)
            ax.text(x, hi + 0.03, f"{k}/{n}", ha="center", va="bottom", fontsize=8.5,
                    bbox=dict(fc="white", ec="none", pad=0.8))
        ax.axhline(0.5, color="0.35", lw=0.7, ls=(0, (4, 2.5)), zorder=0.5)
        ax.set_xticks([0, 1])
        ax.set_xticklabels(["opened", "not opened"])
        ax.set_xlabel(xlabel)
        ax.tick_params(axis="x", length=0)
        ax.set_xlim(-0.6, 1.6)
        ax.set_ylim(0, 1.1)
        ax.set_yticks([0, 0.25, 0.5, 0.75, 1])
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: "0" if v == 0 else ("1" if v == 1 else f2(v))))
        panel_title(ax, letter, title, f"Fisher's exact {fmt_p(fis['p'])}, OR = {fis['odds_ratio']:.2f}")
    axes[1].text(0.5, 0.515, "chance", ha="center", va="bottom", fontsize=8, color="0.3")
    axes[0].set_ylabel("Wrong-label rejection\n(proportion of wrong-label trials)")
    save(fig, fig_dir, "fig_factsheet")


def fig_order(cell, R, fig_dir, rng):
    order = R["process"]["order_effects"]
    spec = [("reliance", "Appropriate reliance", "Proportion of trials", (-0.04, 1.04), False),
            ("trust", "Trust (Jian et al.)", f"Trust score (1{ND}7)", (1, 7), False),
            ("log_rt", "Decision time", "Seconds (log scale)", (1, 300), True)]
    fig, axes = plt.subplots(1, 3, figsize=(FULL_W, 2.55), layout="constrained")
    fig.get_layout_engine().set(w_pad=0.04, wspace=0.10)
    blocks = [1, 2, 3, 4]
    for ax, letter, (dv, title, ylabel, ylim, logt) in zip(axes, "abc", spec):
        w = wide(cell, dv, by="blockIndex", levels=blocks).dropna()
        jit = jitter(w.index, 0.06)
        for pid, row in w.iterrows():
            v = np.exp(row.values) if logt else row.values
            ax.plot(np.array(blocks) + jit[pid], v, color="0.6", lw=0.45, alpha=0.35, zorder=1)
        ms, los, his = [], [], []
        for b in blocks:
            m = w[b].mean()
            lo, hi = boot_ci_local(w[b].values, rng)
            if logt:
                m, lo, hi = np.exp(m), np.exp(lo), np.exp(hi)
            ms.append(m), los.append(lo), his.append(hi)
        ms, los, his = map(np.array, (ms, los, his))
        ax.plot(blocks, ms, color="black", lw=1.0, zorder=3)
        ax.errorbar(blocks, ms, yerr=[ms - los, his - ms], fmt="o", ms=4.5, mfc="white", mec="black", mew=0.8,
                    ecolor="black", elinewidth=1.0, capsize=0, zorder=4)
        ax.set_xticks(blocks)
        ax.set_xlim(0.6, 4.4)
        ax.set_xlabel("Part (position in session)")
        ax.tick_params(axis="x", length=0)
        if logt:
            ax.set_yscale("log")
            ax.yaxis.set_major_locator(FixedLocator([1, 2, 5, 10, 20, 50, 100, 200]))
            ax.yaxis.set_minor_locator(NullLocator())
            ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
            ax.set_ylim(*ylim)  # same range as the decision-time panel of fig_confidence_time
        else:
            ax.set_ylim(*ylim)
            if dv == "reliance":
                ax.set_yticks([0, 0.25, 0.5, 0.75, 1])
                ax.yaxis.set_major_formatter(
                    FuncFormatter(lambda v, _: "0" if v == 0 else ("1" if v == 1 else f2(v))))
        ax.set_ylabel(ylabel)
        fr = order[dv]["friedman"]
        # short form: the full "Friedman ..." string is wider than these narrow panels (runs off the canvas)
        panel_title(ax, letter, title, rf"$\chi^2$({fr['df']}) = {fr['chi2']:.2f}, {fmt_p(fr['p'])}")
    save(fig, fig_dir, "fig_order")


def make_figures(cell, trials, pp, results, N, fig_dir: Path, seed: int = 20261109, nboot: int = 10000):
    style()
    fig_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed + 1)  # display-only CIs; independent of the analysis RNG
    desc, omni = results["descriptives"], results["omnibus"]

    fig_reliance(cell, results, N, fig_dir)
    two_panel_dist(cell, desc, omni, [
        ("trust", "Trust (Jian et al.)", f"Trust score (1{ND}7)", (1, 7), False, 1),
        ("fairness", "Perceived fairness", f"Fairness score (1{ND}7)", (1, 7), False, 1),
    ], fig_dir, "fig_trust_fairness")
    two_panel_dist(cell, desc, omni, [
        ("tension", "Tension", f"Tension (1{ND}7)", (0.7, 7.3), False, 1),
        ("frustration", "Frustration (NASA-TLX)", f"Frustration (0{ND}100)", (-4, 104), False, 20),
    ], fig_dir, "fig_affect")
    two_panel_dist(cell, desc, omni, [
        ("confidence", "Decision confidence", f"Confidence (1{ND}7, mean of 2 trials)", (0.7, 7.3), False, 1),
        ("rt_s", "Decision time", "Seconds (cell median; log scale)", (1, 300), True, None),
    ], fig_dir, "fig_confidence_time")
    fig_overreliance(pp, results, fig_dir, rng)
    fig_preference(results, fig_dir)
    fig_effects(results, fig_dir)
    fig_factsheet(trials, results, fig_dir)
    fig_order(cell, results, fig_dir, rng)
