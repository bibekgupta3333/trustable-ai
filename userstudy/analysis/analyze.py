#!/usr/bin/env python3
"""
CEN5728 Group 4 user study: reproducible statistical analysis.

Within-subjects design, one IV (explanation condition, 4 levels):
  A Label only, B Static reason, C Interactive Why?, D Counterfactual.
Each participant sees each condition in one part with 2 posts
(one correct AI label, one wrong AI label). Williams-order counterbalancing.

Inputs : userstudy/data/completed/{trials,surveys,participants,exit}.csv
Outputs: userstudy/report/figures/*.pdf|png, userstudy/report/tables/*.tex,
         userstudy/analysis/results.json, userstudy/analysis/results.md

Run:  python3 userstudy/analysis/analyze.py
Depends only on numpy, pandas, scipy, statsmodels, matplotlib.
All numbers in the outputs are computed here from the CSVs; nothing is hard-coded.
"""
from __future__ import annotations

import itertools
import json
import math
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.anova import AnovaRM
from statsmodels.stats.multitest import multipletests

warnings.filterwarnings("ignore", category=RuntimeWarning)

# --------------------------------------------------------------------------
# Paths and constants
# --------------------------------------------------------------------------
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent  # userstudy/
DATA = ROOT / "data" / "completed"
REPORT = ROOT / "report"
FIG = REPORT / "figures"
TAB = REPORT / "tables"
OUT_JSON = HERE / "results.json"
OUT_MD = HERE / "results.md"

ALPHA = 0.05
SEED = 20261109
NBOOT = 10000
TIMING_CUTOFF_MS = 120_000  # server: timingFlag = hiddenCount > 0 or decisionTimeMs > 120 s

CONDS = ["A", "B", "C", "D"]
CNAME = {"A": "Label only", "B": "Static reason", "C": "Interactive Why?", "D": "Counterfactual"}
CFULL = {c: f"{c} {CNAME[c]}" for c in CONDS}
CWRAP = {"A": "Label\nonly", "B": "Static\nreason", "C": "Interactive\nWhy?", "D": "Counter-\nfactual"}
CTICK = {c: f"{c}\n{CWRAP[c]}" for c in CONDS}
# Okabe-Ito colour-blind-safe palette, fixed per condition across all figures
COLORS = {"A": "#E69F00", "B": "#0072B2", "C": "#009E73", "D": "#CC79A7"}

# DV registry: key -> (label, short unit/scale, kind)
DVS = {
    "reliance": ("Appropriate reliance", "0--1", "prop"),
    "wrong_reject": ("Wrong-label rejection", "0/1", "binary"),
    "correct_accept": ("Correct-label acceptance", "0/1", "binary"),
    "confidence": ("Confidence", "1--7", "cont"),
    "rt_s": ("Decision time", "s", "cont"),
    "trust": ("Trust", "1--7", "cont"),
    "fairness": ("Perceived fairness", "1--7", "cont"),
    "tension": ("Tension", "1--7", "cont"),
    "frustration": ("Frustration", "0--100", "cont"),
}
FRIEDMAN_DVS = ["reliance", "confidence", "rt_s", "trust", "fairness", "tension", "frustration"]
ANOVA_DVS = ["trust", "fairness", "confidence", "log_rt", "frustration", "tension"]
COCHRAN_DVS = ["wrong_reject", "correct_accept"]

RESULTS: dict = {}
MD: list[str] = []


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def to_bool(s: pd.Series) -> pd.Series:
    """Map TRUE/FALSE strings, Python bools and blanks to a nullable boolean."""
    m = {"true": True, "false": False, "1": True, "0": False}

    def conv(v):
        if isinstance(v, (bool, np.bool_)):
            return bool(v)
        if v is None or (isinstance(v, float) and math.isnan(v)):
            return pd.NA
        return m.get(str(v).strip().lower(), pd.NA)

    return s.map(conv).astype("boolean")


def fmt_p(p, tex=False) -> str:
    if p is None or (isinstance(p, float) and not np.isfinite(p)):
        return "n/a"
    if p < 0.001:
        return "$<$.001" if tex else "<.001"
    s = f"{p:.3f}"
    return s[1:] if s.startswith("0") else s


def fnum(x, d=2, tex=False) -> str:
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "--" if tex else "n/a"
    s = f"{x:.{d}f}"
    if tex and s.startswith("-"):
        s = "$-$" + s[1:]
    return s


def fprop(x, d=2, tex=False) -> str:
    """fnum without the leading zero, for values bounded by 1."""
    s = fnum(x, d, tex)
    for pre in ("$-$0.", "-0.", "0."):
        if s.startswith(pre):
            return pre[:-2] + s[len(pre) - 1:]
    return s


def tex_esc(s: str) -> str:
    rep = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
           "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    return "".join(rep.get(ch, ch) for ch in str(s))


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating, float)):
        return None if not np.isfinite(o) else float(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if o is pd.NA:
        return None
    return o


def describe(x) -> dict:
    x = pd.Series(x, dtype=float).dropna()
    n = len(x)
    if n == 0:
        return dict(n=0, mean=np.nan, sd=np.nan, median=np.nan, q1=np.nan, q3=np.nan, iqr=np.nan, min=np.nan, max=np.nan)
    q1, q3 = np.percentile(x, [25, 75])
    return dict(n=n, mean=x.mean(), sd=x.std(ddof=1) if n > 1 else np.nan, median=x.median(),
                q1=q1, q3=q3, iqr=q3 - q1, min=x.min(), max=x.max())


RNG = np.random.default_rng(SEED)


def boot_ci(x, nboot=NBOOT, level=0.95):
    """Percentile bootstrap CI of the mean (participants resampled)."""
    x = np.asarray(pd.Series(x, dtype=float).dropna())
    if len(x) == 0:
        return (np.nan, np.nan)
    if np.all(x == x[0]):
        return (float(x[0]), float(x[0]))
    idx = RNG.integers(0, len(x), size=(nboot, len(x)))
    m = x[idx].mean(axis=1)
    a = (1 - level) / 2
    return (float(np.quantile(m, a)), float(np.quantile(m, 1 - a)))


def wide(cell: pd.DataFrame, dv: str, by="condition", levels=CONDS) -> pd.DataFrame:
    w = cell.pivot(index="pid", columns=by, values=dv)
    return w.reindex(columns=levels)


def friedman(w: pd.DataFrame) -> dict:
    w = w.dropna()
    n, k = w.shape
    out = dict(test="Friedman", n=n, k=k, df=k - 1, chi2=np.nan, p=np.nan, W=np.nan, note="")
    if n < 2:
        out["note"] = "not computable (n<2)"
        return out
    if np.all(w.values == w.values[:, [0]]):
        out.update(chi2=0.0, p=1.0, W=0.0, note="all conditions tied within every participant")
        return out
    chi2, p = stats.friedmanchisquare(*[w[c].values for c in w.columns])
    if not np.isfinite(chi2):
        out["note"] = "not computable (degenerate ranks)"
        return out
    out.update(chi2=float(chi2), p=float(p), W=float(chi2 / (n * (k - 1))))
    return out


def cochran_q(w: pd.DataFrame) -> dict:
    w = w.dropna()
    n, k = w.shape
    out = dict(test="Cochran's Q", n=n, k=k, df=k - 1, Q=np.nan, p=np.nan, eta_Q=np.nan, note="")
    x = w.values.astype(float)
    if not np.isin(x, [0, 1]).all():
        out["note"] = "not computable (non-binary cells)"
        return out
    T = x.sum(axis=0)
    R = x.sum(axis=1)
    N = x.sum()
    den = k * N - (R ** 2).sum()
    if den == 0:
        out["note"] = "not computable (every participant constant across conditions)"
        return out
    Q = (k - 1) * (k * (T ** 2).sum() - N ** 2) / den
    out.update(Q=float(Q), p=float(stats.chi2.sf(Q, k - 1)), eta_Q=float(Q / (n * (k - 1))),
               col_sums={c: int(t) for c, t in zip(w.columns, T)})
    return out


def helmert_orthonormal(k):
    """k x (k-1) orthonormal contrast matrix."""
    C = np.zeros((k, k - 1))
    for j in range(1, k):
        C[:j, j - 1] = 1.0
        C[j, j - 1] = -j
        C[:, j - 1] /= np.linalg.norm(C[:, j - 1])
    return C


def rm_anova(w: pd.DataFrame, dv_name: str) -> dict:
    """One-way RM ANOVA computed by hand (cross-checked against statsmodels AnovaRM),
    with partial eta^2, Shapiro-Wilk on residuals, Mauchly's test, GG/HF epsilon."""
    w = w.dropna()
    n, k = w.shape
    Y = w.values.astype(float)
    out = dict(test="RM ANOVA", n=n, k=k)
    if n < 3:
        out["note"] = "not computable (n<3)"
        return out
    gm = Y.mean()
    ss_cond = n * ((Y.mean(axis=0) - gm) ** 2).sum()
    ss_subj = k * ((Y.mean(axis=1) - gm) ** 2).sum()
    ss_tot = ((Y - gm) ** 2).sum()
    ss_err = ss_tot - ss_cond - ss_subj
    df1, df2 = k - 1, (n - 1) * (k - 1)
    F = (ss_cond / df1) / (ss_err / df2) if ss_err > 0 else np.nan
    p = float(stats.f.sf(F, df1, df2)) if np.isfinite(F) else np.nan
    eta_p = ss_cond / (ss_cond + ss_err) if (ss_cond + ss_err) > 0 else np.nan
    # statsmodels cross-check
    long = w.reset_index().melt(id_vars="pid", var_name="condition", value_name="y")
    try:
        sm = AnovaRM(long, depvar="y", subject="pid", within=["condition"]).fit().anova_table
        F_sm = float(sm["F Value"].iloc[0])
        out["F_statsmodels"] = F_sm
        out["statsmodels_agrees"] = bool(np.isclose(F_sm, F, rtol=1e-6)) if np.isfinite(F) else None
    except Exception as e:  # pragma: no cover
        out["F_statsmodels"] = None
        out["statsmodels_error"] = str(e)
    # residuals of the additive subject + condition model
    resid = Y - Y.mean(axis=1, keepdims=True) - Y.mean(axis=0, keepdims=True) + gm
    r = resid.ravel()
    if np.ptp(r) > 0 and len(r) >= 3:
        sw = stats.shapiro(r)
        out["shapiro_W"], out["shapiro_p"] = float(sw.statistic), float(sw.pvalue)
    else:
        out["shapiro_W"], out["shapiro_p"] = np.nan, np.nan
    # sphericity
    C = helmert_orthonormal(k)
    Z = Y @ C
    S = np.cov(Z, rowvar=False, ddof=1)
    pdim = k - 1
    trS = np.trace(S)
    eps_gg = (trS ** 2) / (pdim * np.trace(S @ S)) if trS > 0 else np.nan
    eps_hf = (n * pdim * eps_gg - 2) / (pdim * (n - 1 - pdim * eps_gg)) if np.isfinite(eps_gg) else np.nan
    eps_hf = min(1.0, eps_hf) if np.isfinite(eps_hf) else np.nan
    detS = np.linalg.det(S)
    if n - 1 > pdim and detS > 0 and trS > 0:
        Wm = detS / ((trS / pdim) ** pdim)
        d = 1 - (2 * pdim ** 2 + pdim + 2) / (6 * pdim * (n - 1))
        chi_m = -(n - 1) * d * np.log(Wm)
        df_m = pdim * (pdim + 1) / 2 - 1
        out.update(mauchly_W=float(Wm), mauchly_chi2=float(chi_m), mauchly_df=int(df_m),
                   mauchly_p=float(stats.chi2.sf(chi_m, df_m)))
    else:
        out.update(mauchly_W=np.nan, mauchly_chi2=np.nan, mauchly_df=None, mauchly_p=np.nan,
                   mauchly_note="not computable (singular contrast covariance or n too small)")
    p_gg = float(stats.f.sf(F, eps_gg * df1, eps_gg * df2)) if np.isfinite(F) and np.isfinite(eps_gg) else np.nan
    out.update(F=float(F) if np.isfinite(F) else np.nan, df1=df1, df2=df2, p=p, partial_eta2=float(eta_p),
               eps_gg=float(eps_gg), eps_hf=float(eps_hf) if np.isfinite(eps_hf) else np.nan, p_gg=p_gg,
               ss_cond=float(ss_cond), ss_err=float(ss_err))
    sph_violated = np.isfinite(out.get("mauchly_p", np.nan)) and out["mauchly_p"] < ALPHA
    out["sphericity_violated"] = bool(sph_violated)
    out["p_reported"] = p_gg if sph_violated else p
    out["p_reported_basis"] = "Greenhouse-Geisser" if sph_violated else "uncorrected; sphericity not rejected"
    return out


def wilcoxon_pair(x, y, alternative="two-sided") -> dict:
    """Wilcoxon signed-rank, zero_method='zsplit', normal approximation (ties and zero
    differences are kept). r = |z| / sqrt(n pairs)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = np.isfinite(x) & np.isfinite(y)
    x, y = x[ok], y[ok]
    d = x - y
    n = len(d)
    out = dict(n=n, n_nonzero=int((d != 0).sum()), median_diff=float(np.median(d)) if n else np.nan,
               mean_diff=float(np.mean(d)) if n else np.nan, T=np.nan, z=np.nan, p=np.nan, r=np.nan, note="")
    if n < 2:
        out["note"] = "not computable (n<2)"
        return out
    if np.all(d == 0):
        out["note"] = "not computable (all differences zero)"
        return out
    try:
        res = stats.wilcoxon(x, y, zero_method="zsplit", method="approx", alternative=alternative)
        # scipy reports z for min(T+, T-) (always <= 0 two-sided); sign it by the direction of x - y
        nz = d[d != 0]
        rk = stats.rankdata(np.abs(nz))
        direction = np.sign(rk[nz > 0].sum() - rk[nz < 0].sum())
        z = abs(float(res.zstatistic)) * direction
        out.update(T=float(res.statistic), z=z, p=float(res.pvalue), r=abs(z) / math.sqrt(n))
    except Exception as e:  # pragma: no cover
        out["note"] = f"not computable ({e})"
    return out


def cronbach_alpha(items: pd.DataFrame) -> dict:
    items = items.dropna()
    k = items.shape[1]
    n = items.shape[0]
    if n < 2:
        return dict(alpha=np.nan, n=n, k=k)
    iv = items.var(axis=0, ddof=1).sum()
    tv = items.sum(axis=1).var(ddof=1)
    a = k / (k - 1) * (1 - iv / tv) if tv > 0 else np.nan
    return dict(alpha=float(a), n=n, k=k)


def fisher_2x2(tab: pd.DataFrame) -> dict:
    t = tab.reindex(index=[True, False], columns=[True, False], fill_value=0)
    a = t.values.astype(int)
    out = dict(table={f"{'opened' if i else 'not_opened'}": {f"{'correct' if j else 'incorrect'}": int(t.loc[i, j])
                                                             for j in [True, False]} for i in [True, False]})
    if (a.sum(axis=0) == 0).any() or (a.sum(axis=1) == 0).any():
        out.update(odds_ratio=np.nan, p=np.nan, note="not computable (empty row or column)")
        return out
    res = stats.fisher_exact(a)
    out.update(odds_ratio=float(res.statistic), p=float(res.pvalue), note="")
    return out


def exact_multinomial_uniform(counts) -> float:
    """Exact multinomial goodness-of-fit p vs. uniform: sum of probabilities of all
    outcomes no more likely than the observed one."""
    counts = list(map(int, counts))
    N, k = sum(counts), len(counts)
    logp = lambda c: (math.lgamma(N + 1) - sum(math.lgamma(ci + 1) for ci in c) - N * math.log(k))
    lp_obs = logp(counts)
    tot = 0.0
    for bars in itertools.combinations(range(N + k - 1), k - 1):
        c, prev = [], -1
        for b in bars:
            c.append(b - prev - 1)
            prev = b
        c.append(N + k - 1 - prev - 1)
        lp = logp(c)
        if lp <= lp_obs + 1e-9:
            tot += math.exp(lp)
    return min(1.0, tot)


def md_table(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    lines = ["| " + " | ".join(map(str, cols)) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for _, r in df.iterrows():
        lines.append("| " + " | ".join(str(v) for v in r.values) + " |")
    return "\n".join(lines)


def write_tex(name: str, colspec: str, header: list[str], rows: list[list[str]], notes: list[str] | None = None):
    lines = ["% Generated by userstudy/analysis/analyze.py; do not edit by hand."]
    lines += [f"% Note for caption: {nt}" for nt in (notes or [])]
    lines += [f"\\begin{{tabular}}{{{colspec}}}", "\\toprule", " & ".join(header) + " \\\\", "\\midrule"]
    for r in rows:
        if r == ["__MIDRULE__"]:
            lines.append("\\midrule")
        else:
            lines.append(" & ".join(r) + " \\\\")
    lines.append("\\bottomrule")
    lines.append("\\end{tabular}")
    (TAB / f"{name}.tex").write_text("\n".join(lines) + "\n")


# --------------------------------------------------------------------------
# Load & clean
# --------------------------------------------------------------------------
def load():
    rd = lambda f: pd.read_csv(DATA / f, encoding="utf-8-sig")
    trials, surveys, parts, exitd = rd("trials.csv"), rd("surveys.csv"), rd("participants.csv"), rd("exit.csv")
    for c in ["isAiCorrect", "groundTruth", "agreed", "detectedError", "timingFlag", "factSheetOpened",
              "explanationOpened", "resumed"]:
        if c in trials:
            trials[c] = to_bool(trials[c])
    if "isPilot" in parts:
        parts["isPilot"] = to_bool(parts["isPilot"])
    return trials, surveys, parts, exitd


def main():
    for d in (FIG, TAB):
        d.mkdir(parents=True, exist_ok=True)
    trials, surveys, parts, exitd = load()

    # ---------------- inclusion ----------------
    incl = parts.copy()
    excl_log = []
    if "isPilot" in incl:
        bad = incl[incl["isPilot"].fillna(False).astype(bool)]
        excl_log += [f"pid {p}: pilot" for p in bad.pid]
        incl = incl[~incl["isPilot"].fillna(False).astype(bool)]
    if "status" in incl:
        bad = incl[incl.status != "completed"]
        excl_log += [f"pid {p}: status {s}" for p, s in zip(bad.pid, bad.status)]
        incl = incl[incl.status == "completed"]
    keep_sessions = set(incl.sessionId)
    trials = trials[trials.sessionId.isin(keep_sessions)].copy()
    surveys = surveys[surveys.sessionId.isin(keep_sessions)].copy()
    exitd = exitd[exitd.sessionId.isin(keep_sessions)].copy()
    # require full data: every condition present in trials and surveys
    complete = []
    for sid, pid in zip(incl.sessionId, incl.pid):
        tc = set(trials.loc[trials.sessionId == sid, "condition"])
        sc = set(surveys.loc[surveys.sessionId == sid, "condition"])
        if set(CONDS) <= tc and set(CONDS) <= sc:
            complete.append(sid)
        else:
            excl_log.append(f"pid {pid}: incomplete conditions (trials {sorted(tc)}, surveys {sorted(sc)})")
    trials = trials[trials.sessionId.isin(complete)].copy()
    surveys = surveys[surveys.sessionId.isin(complete)].copy()
    exitd = exitd[exitd.sessionId.isin(complete)].copy()
    incl = incl[incl.sessionId.isin(complete)].copy()
    N = incl.pid.nunique()
    if incl.pid.duplicated().any():
        raise SystemExit("Duplicate pid among included sessions; resolve before analysis.")

    # ---------------- trial-level derived ----------------
    trials["correct"] = (trials["agreed"] == trials["isAiCorrect"]).astype(bool)
    # consistency checks against fields recorded by the app
    chk = {}
    wrong = trials[~trials.isAiCorrect.astype(bool)]
    chk["detectedError_equals_not_agreed_on_wrong_trials"] = bool(
        (wrong["detectedError"].astype(bool) == ~wrong["agreed"].astype(bool)).all())
    if {"aiLabel", "groundTruth"} <= set(trials.columns):
        # aiLabel 'accurate' is correct iff groundTruth is True
        implied = (trials.aiLabel == "accurate") == trials.groundTruth.astype(bool)
        chk["isAiCorrect_matches_aiLabel_vs_groundTruth"] = bool((implied == trials.isAiCorrect.astype(bool)).all())
    trials["rt_s_trial"] = trials["decisionTimeMs"] / 1000.0
    trials["timingFlag"] = trials["timingFlag"].fillna(False).astype(bool)
    n_trials = len(trials)
    per_cell_counts = trials.groupby(["pid", "condition"]).agg(
        n=("correct", "size"), n_wrong=("isAiCorrect", lambda s: int((~s.astype(bool)).sum())))
    design_ok = bool(((per_cell_counts.n == 2) & (per_cell_counts.n_wrong == 1)).all())

    # timing flags
    tf = trials[trials.timingFlag]
    timing = dict(
        rule="timingFlag = tab hidden during trial (hiddenCount>0) OR decisionTimeMs > 120 s (server rule)",
        decision_time_definition="decisionTimeMs = raw response latency minus time the tab was hidden",
        n_flagged=int(len(tf)), n_trials=n_trials,
        n_over_120s=int((trials.decisionTimeMs > TIMING_CUTOFF_MS).sum()),
        n_hidden=int((trials.get("hiddenCount", pd.Series(0, index=trials.index)) > 0).sum()),
        flagged=[dict(pid=int(r.pid), condition=r.condition, decision_s=round(r.decisionTimeMs / 1000, 1),
                      raw_s=round(r.decisionTimeRawMs / 1000, 1) if "decisionTimeRawMs" in trials else None,
                      hidden_count=int(r.hiddenCount) if "hiddenCount" in trials else None)
                 for r in tf.itertuples()],
        handling=("Primary: per-cell median of decisionTimeMs over the cell's trials (with 2 trials = their mean), "
                  "all trials retained; RM ANOVA uses log(seconds). Sensitivity: flagged trials removed "
                  "before the cell median (cells left empty drop that participant from the test)."),
    )

    # ---------------- cell-level (pid x condition) ----------------
    def cell_fn(g):
        w = g[~g.isAiCorrect.astype(bool)]
        c = g[g.isAiCorrect.astype(bool)]
        clean = g[~g.timingFlag]
        return pd.Series(dict(
            blockIndex=int(g.blockIndex.iloc[0]),
            reliance=g.correct.mean(),
            wrong_reject=w.correct.mean() if len(w) else np.nan,
            correct_accept=c.agreed.astype(float).mean() if len(c) else np.nan,
            confidence=g.confidence.mean(),
            rt_s=g.rt_s_trial.median(),
            rt_s_clean=clean.rt_s_trial.median() if len(clean) else np.nan,
            factsheet_rate=g.factSheetOpened.astype(float).mean(),
        ))

    cell = trials.groupby(["pid", "condition"]).apply(cell_fn, include_groups=False).reset_index()
    cell["log_rt"] = np.log(cell["rt_s"])
    cell["log_rt_clean"] = np.log(cell["rt_s_clean"])

    item_s = [f"trust_{i:02d}_s" for i in range(1, 13)]
    item_raw = [f"trust_{i:02d}" for i in range(1, 13)]
    surveys["trust"] = surveys[item_s].mean(axis=1)
    surveys["fairness"] = surveys[["fairness1", "fairness2"]].mean(axis=1)
    chk["trust_recomputed_equals_trustMean"] = bool(np.allclose(surveys.trust, surveys.trustMean))
    chk["fairness_recomputed_equals_fairnessMean"] = bool(np.allclose(surveys.fairness, surveys.fairnessMean))
    # reverse scoring sanity: items whose scored value = 8 - raw
    rev = [i + 1 for i, (r, s) in enumerate(zip(item_raw, item_s)) if (surveys[s] == 8 - surveys[r]).all()
           and not (surveys[s] == surveys[r]).all()]
    chk["reverse_scored_items_detected"] = rev
    surveys = surveys.rename(columns={"frustrationTlx": "frustration"})
    cell = cell.merge(surveys[["pid", "condition", "trust", "fairness", "tension", "frustration"] + item_s],
                      on=["pid", "condition"], how="left")

    # verification against the server-side per-participant summary
    srv = {}
    for c in CONDS:
        col = f"appropriateRelianceRate_{c}"
        if col in incl:
            m = cell[cell.condition == c].set_index("pid").reliance.reindex(incl.pid)
            srv[c] = bool(np.allclose(m.values, incl[col].values.astype(float), equal_nan=True))
    if "appropriateRelianceRate" in incl:
        ov = trials.groupby("pid").correct.mean().reindex(incl.pid)
        srv["overall"] = bool(np.allclose(ov.values, incl.appropriateRelianceRate.astype(float).values))
    chk["reliance_matches_server_participants_csv"] = srv
    chk["design_2_trials_per_cell_1_wrong"] = design_ok

    RESULTS["meta"] = dict(N=N, n_trials=n_trials, n_surveys=len(surveys), alpha=ALPHA, seed=SEED, nboot=NBOOT,
                           exclusions=excl_log, condition_orders=incl.conditionOrder.value_counts().to_dict()
                           if "conditionOrder" in incl else None,
                           checks=chk, timing=timing,
                           duration_min=describe(incl.durationMin) if "durationMin" in incl else None)

    # ---------------- 1. descriptives ----------------
    desc = {}
    for dv in list(DVS) + ["rt_s_clean"]:
        desc[dv] = {c: describe(cell.loc[cell.condition == c, dv]) for c in CONDS}
        for c in CONDS:
            desc[dv][c]["ci95_boot"] = boot_ci(cell.loc[cell.condition == c, dv])
    RESULTS["descriptives"] = desc

    # overall
    pp = trials.groupby("pid").apply(lambda g: pd.Series(dict(
        reliance=g.correct.mean(),
        detection=g.loc[~g.isAiCorrect.astype(bool), "correct"].mean(),
        agree_correct=g.loc[g.isAiCorrect.astype(bool), "agreed"].astype(float).mean(),
        agree_wrong=g.loc[~g.isAiCorrect.astype(bool), "agreed"].astype(float).mean(),
    )), include_groups=False)
    wr = trials[~trials.isAiCorrect.astype(bool)]
    cr = trials[trials.isAiCorrect.astype(bool)]
    k_det, n_det = int(wr.correct.sum()), len(wr)
    bt = stats.binomtest(k_det, n_det, 0.5, alternative="greater")
    ci_cp = bt.proportion_ci(confidence_level=0.95, method="exact")  # one-sided test -> one-sided CI
    bt2 = stats.binomtest(k_det, n_det, 0.5)
    ci_cp2 = bt2.proportion_ci(confidence_level=0.95, method="exact")
    det_vs_chance_pp = wilcoxon_pair(pp.detection.values, np.full(len(pp), 0.5), alternative="greater")
    agree_cw = wilcoxon_pair(pp.agree_correct.values, pp.agree_wrong.values)
    pooled_tab = pd.crosstab(trials.isAiCorrect.astype(bool), trials.agreed.astype(bool))
    overall = dict(
        per_participant=dict(reliance=describe(pp.reliance), detection=describe(pp.detection),
                             agree_correct=describe(pp.agree_correct), agree_wrong_overreliance=describe(pp.agree_wrong)),
        pooled=dict(
            reliance=dict(k=int(trials.correct.sum()), n=n_trials, rate=trials.correct.mean()),
            detection=dict(k=k_det, n=n_det, rate=k_det / n_det),
            correct_acceptance=dict(k=int(cr.agreed.astype(bool).sum()), n=len(cr), rate=cr.agreed.astype(float).mean()),
            overreliance=dict(k=int(wr.agreed.astype(bool).sum()), n=len(wr), rate=wr.agreed.astype(float).mean()),
            underreliance=dict(k=int((~cr.agreed.astype(bool)).sum()), n=len(cr), rate=1 - cr.agreed.astype(float).mean()),
        ),
        binomial_detection_vs_chance=dict(k=k_det, n=n_det, p_one_sided=float(bt.pvalue), alternative="greater",
                                          ci95_one_sided_lower=float(ci_cp.low),
                                          ci95_two_sided=[float(ci_cp2.low), float(ci_cp2.high)],
                                          note="Pooled trials treated as independent (they are nested in participants)."),
        wilcoxon_detection_vs_0_5_per_participant=det_vs_chance_pp,
        wilcoxon_agree_correct_vs_wrong=agree_cw,
        pooled_agreement_table={str(bool(i)): {str(bool(j)): int(pooled_tab.loc[i, j]) if (i in pooled_tab.index and j in pooled_tab.columns) else 0
                                               for j in [True, False]} for i in [True, False]},
    )
    RESULTS["overall"] = overall

    # ---------------- 2. omnibus ----------------
    omni = {}
    for dv in FRIEDMAN_DVS + ["rt_s_clean"]:
        omni.setdefault(dv, {})["friedman"] = friedman(wide(cell, dv))
    for dv in ANOVA_DVS + ["log_rt_clean"]:
        omni.setdefault(dv, {})["rm_anova"] = rm_anova(wide(cell, dv), dv)
    for dv in COCHRAN_DVS:
        omni.setdefault(dv, {})["cochran"] = cochran_q(wide(cell, dv))
    RESULTS["omnibus"] = omni

    # ---------------- 3. post hoc ----------------
    posthoc = {}
    pairs = list(itertools.combinations(CONDS, 2))
    for dv in FRIEDMAN_DVS + COCHRAN_DVS:
        w = wide(cell, dv).dropna()
        rows = []
        for a, b in pairs:
            r = wilcoxon_pair(w[a].values, w[b].values)
            r.update(pair=f"{a}-{b}")
            rows.append(r)
        ps = [r["p"] for r in rows]
        idx = [i for i, p in enumerate(ps) if np.isfinite(p)]
        if idx:
            rej, padj, _, _ = multipletests([ps[i] for i in idx], alpha=ALPHA, method="holm")
            for j, i in enumerate(idx):
                rows[i]["p_holm"] = float(padj[j])
                rows[i]["sig_holm"] = bool(rej[j])
        for r in rows:
            r.setdefault("p_holm", np.nan)
            r.setdefault("sig_holm", False)
        omn = omni[dv].get("friedman", omni[dv].get("cochran"))
        posthoc[dv] = dict(omnibus_p=omn["p"], omnibus_significant=bool(np.isfinite(omn["p"]) and omn["p"] < ALPHA),
                           pairs=rows)
    RESULTS["posthoc"] = posthoc

    # ---------------- 4. reliability ----------------
    alpha_res = dict(pooled=cronbach_alpha(surveys[item_s]),
                     note="Pooled over all participant x part rows (rows are not independent).")
    alpha_res["per_condition"] = {c: cronbach_alpha(surveys.loc[surveys.condition == c, item_s]) for c in CONDS}
    # subscales by Jian (items 1-5 distrust, 6-12 trust)
    alpha_res["distrust_items_1_5_pooled"] = cronbach_alpha(surveys[item_s[:5]])
    alpha_res["trust_items_6_12_pooled"] = cronbach_alpha(surveys[item_s[5:]])
    RESULTS["reliability"] = alpha_res

    # ---------------- 5. process measures ----------------
    proc = {}
    fs = {}
    for c in CONDS:
        g = trials[trials.condition == c]
        fs[c] = dict(k=int(g.factSheetOpened.astype(bool).sum()), n=len(g),
                     rate=float(g.factSheetOpened.astype(float).mean()),
                     participants_any=int(g.groupby("pid").factSheetOpened.apply(lambda s: s.astype(bool).any()).sum()))
    proc["factsheet_by_condition"] = fs
    proc["factsheet_friedman"] = friedman(wide(cell, "factsheet_rate"))
    gC = trials[trials.condition == "C"]
    eo = gC.explanationOpened.astype("boolean")
    proc["why_opening_C"] = dict(k=int(eo.fillna(False).sum()), n=int(eo.notna().sum()), rate=float(eo.astype(float).mean()),
                                 participants_any=int(gC.groupby("pid").explanationOpened.apply(lambda s: s.fillna(False).astype(bool).any()).sum()),
                                 n_participants=int(gC.pid.nunique()),
                                 factors_expanded_trials=int(gC.factorsExpanded.notna().sum()) if "factorsExpanded" in gC else None)
    wr_t = trials[~trials.isAiCorrect.astype(bool)]
    proc["fisher_factsheet_wrong_trials"] = fisher_2x2(pd.crosstab(wr_t.factSheetOpened.astype(bool), wr_t.correct))
    proc["fisher_factsheet_all_trials"] = fisher_2x2(pd.crosstab(trials.factSheetOpened.astype(bool), trials.correct))
    wrC = wr_t[wr_t.condition == "C"]
    proc["fisher_why_wrong_trials_C"] = fisher_2x2(pd.crosstab(wrC.explanationOpened.fillna(False).astype(bool), wrC.correct))
    proc["fisher_why_all_trials_C"] = fisher_2x2(pd.crosstab(gC.explanationOpened.fillna(False).astype(bool), gC.correct))
    # confidence vs correctness
    cc = trials.groupby(["pid", "correct"]).confidence.mean().unstack()
    both = cc.dropna()
    proc["confidence_correct_vs_incorrect"] = dict(
        trial_level=dict(correct=describe(trials.loc[trials.correct, "confidence"]),
                         incorrect=describe(trials.loc[~trials.correct, "confidence"]),
                         mannwhitney=dict(zip(["U", "p"], map(float, stats.mannwhitneyu(
                             trials.loc[trials.correct, "confidence"], trials.loc[~trials.correct, "confidence"],
                             alternative="two-sided")))) if (~trials.correct).any() and trials.correct.any() else None,
                         note="Trials nested in participants; descriptive only."),
        per_participant_wilcoxon=dict(n_with_both=len(both), **wilcoxon_pair(both[True].values, both[False].values))
        if len(both) else None,
    )
    # order / position
    order = {}
    for dv in ["reliance", "trust", "log_rt"]:
        w = wide(cell, dv, by="blockIndex", levels=[1, 2, 3, 4])
        order[dv] = dict(friedman=friedman(w), by_block={int(b): describe(w[b]) for b in w.columns})
    proc["order_effects"] = order
    RESULTS["process"] = proc

    # ---------------- 6. exit ----------------
    demo_cols = [c for c in ["ageRange", "gender", "education", "socialMediaUse", "labelExposure"] if c in exitd]
    demo = {c: exitd[c].fillna("(blank)").value_counts().to_dict() for c in demo_cols}
    pref = exitd.preferredCondition.value_counts().reindex(CONDS, fill_value=0)
    chi = stats.chisquare(pref.values)
    pref_res = dict(counts=pref.to_dict(), n=int(pref.sum()), chi2=float(chi.statistic), df=len(CONDS) - 1,
                    p=float(chi.pvalue), expected_per_cell=pref.sum() / len(CONDS),
                    exact_multinomial_p=exact_multinomial_uniform(pref.values),
                    note="Expected counts < 5, so the exact multinomial p is preferred over the chi-square approximation.")
    comments = [dict(pid=int(r.pid), comment=str(r.comment)) for r in exitd.itertuples()
                if isinstance(r.comment, str) and r.comment.strip()]
    RESULTS["exit"] = dict(demographics=demo, preference=pref_res, comments=comments)

    # ---------------- 7. hypotheses ----------------
    def dec(p):
        return "reject H0" if np.isfinite(p) and p < ALPHA else "fail to reject H0"

    fr = lambda dv: omni[dv]["friedman"]
    hyps = []
    for hid, dv, lab in [("H0_1", "reliance", "no difference in appropriate reliance across A-D"),
                         ("H0_2", "trust", "no difference in trust across A-D"),
                         ("H0_4", "fairness", "no difference in perceived fairness across A-D")]:
        f = fr(dv)
        hyps.append(dict(id=hid, h0=lab, test="Friedman", statistic=f"chi2({f['df']}) = {fnum(f['chi2'])}",
                         p=f["p"], effect=f"W = {fnum(f['W'], 3)}", decision=dec(f["p"]), n=f["n"]))
    q = omni["wrong_reject"]["cochran"]
    hyps.insert(2, dict(id="H0_3", h0="no difference in wrong-label rejection across A-D", test="Cochran's Q",
                        statistic=f"Q({q['df']}) = {fnum(q['Q'])}", p=q["p"], effect=f"eta_Q = {fnum(q['eta_Q'], 3)}",
                        decision=dec(q["p"]), n=q["n"]))
    b = overall["binomial_detection_vs_chance"]
    hyps.append(dict(id="H0_5", h0="overall wrong-label detection = chance (.5); H1: > .5",
                     test="Exact binomial (one-sided)", statistic=f"{b['k']}/{b['n']} = {fnum(b['k'] / b['n'], 3)}",
                     p=b["p_one_sided"], effect=f"95% CI [{fnum(b['ci95_two_sided'][0], 3)}, {fnum(b['ci95_two_sided'][1], 3)}]",
                     decision=dec(b["p_one_sided"]), n=b["n"]))
    # parametric companion for trust / fairness
    for h in hyps:
        dvm = {"H0_2": "trust", "H0_4": "fairness"}.get(h["id"])
        if dvm:
            a = omni[dvm]["rm_anova"]
            h["parametric_check"] = (f"RM ANOVA F({a['df1']},{a['df2']}) = {fnum(a['F'])}, p = {fmt_p(a['p_reported'])} ".replace("p = <", "p < ") +
                                     f"({a['p_reported_basis']}), partial eta2 = {fnum(a['partial_eta2'], 3)}")
    RESULTS["hypotheses"] = hyps

    # ------------------------------------------------------------------
    # Tables
    # ------------------------------------------------------------------
    make_tables(cell, desc, omni, posthoc, overall, proc, RESULTS["exit"], alpha_res, N)
    # ------------------------------------------------------------------
    # Figures
    # ------------------------------------------------------------------
    make_figures(cell, trials, pp, RESULTS, N)
    # ------------------------------------------------------------------
    # results.json / results.md
    # ------------------------------------------------------------------
    OUT_JSON.write_text(json.dumps(jsonable(RESULTS), indent=2))
    write_md(cell, desc, omni, posthoc, overall, proc, alpha_res, hyps, timing, chk, N, excl_log)
    print(f"Done. N={N}. Wrote {OUT_JSON}, {OUT_MD}, tables in {TAB}, figures in {FIG}")


# --------------------------------------------------------------------------
# Tables
# --------------------------------------------------------------------------
DESC_ROWS = [("reliance", 2), ("wrong_reject", 2), ("correct_accept", 2), ("trust", 2), ("fairness", 2),
             ("confidence", 2), ("rt_s", 1), ("tension", 2), ("frustration", 1)]


def cond_hdr_tex(c):
    return f"\\textsf{{{c}}} " + tex_esc(CNAME[c]).replace("Why?", "\\emph{Why?}")


def dv_label_tex(dv):
    lab, unit, _ = DVS[dv]
    return f"{tex_esc(lab)} ({unit})"


def make_tables(cell, desc, omni, posthoc, overall, proc, exitres, alpha_res, N):
    hdr = ["Measure"] + [cond_hdr_tex(c) for c in CONDS]
    rows = []
    for dv, d in DESC_ROWS:
        fm = fprop if DVS[dv][2] in ("prop", "binary") else fnum
        rows.append([dv_label_tex(dv)] + [f"{fm(desc[dv][c]['mean'], d, True)} ({fm(desc[dv][c]['sd'], d, True)})"
                                          for c in CONDS])
    write_tex("tab_descriptives", "l" + "c" * 4, hdr, rows,
              [f"Cells are M (SD) across N = {N} participants. Reliance measures are per-condition proportions of "
               "2 trials (values 0, .5, 1) or single-trial 0/1 outcomes. Decision time is the participant's median "
               "over the condition's trials, hidden-tab time removed."])
    rows = []
    for dv, d in DESC_ROWS:
        if DVS[dv][2] == "binary":
            rows.append([dv_label_tex(dv)] + [f"{int(round(desc[dv][c]['mean'] * N))}/{N} ({100 * desc[dv][c]['mean']:.0f}\\%)"
                                              for c in CONDS])
            continue
        fm = fprop if DVS[dv][2] == "prop" else fnum
        rows.append([dv_label_tex(dv)] + [f"{fm(desc[dv][c]['median'], d, True)} [{fm(desc[dv][c]['q1'], d, True)}, "
                                          f"{fm(desc[dv][c]['q3'], d, True)}]" for c in CONDS])
    write_tex("tab_descriptives_median", "l" + "c" * 4, hdr, rows,
              [f"Cells are Mdn [Q1, Q3] across N = {N} participants."])

    # tests table
    hdr = ["Measure", "Test", "Statistic", "$p$", "Effect size", "Decision"]
    rows = []

    def decision(p):
        return "Reject" if np.isfinite(p) and p < ALPHA else "Fail to reject"

    order = ["reliance", "wrong_reject", "correct_accept", "trust", "fairness", "confidence", "rt_s", "tension", "frustration"]
    for dv in order:
        lab = tex_esc(DVS[dv][0])
        if "friedman" in omni.get(dv, {}):
            f = omni[dv]["friedman"]
            rows.append([lab, "Friedman", f"$\\chi^2({f['df']})={fnum(f['chi2'], 2)}$", fmt_p(f["p"], True),
                         f"$W={fprop(f['W'], 3)}$", decision(f["p"])])
        if "cochran" in omni.get(dv, {}):
            q = omni[dv]["cochran"]
            rows.append([lab, "Cochran's $Q$", f"$Q({q['df']})={fnum(q['Q'], 2)}$", fmt_p(q["p"], True),
                         f"$\\eta^2_Q={fprop(q['eta_Q'], 3)}$", decision(q["p"])])
        adv = "log_rt" if dv == "rt_s" else dv
        if adv in omni and "rm_anova" in omni[adv]:
            a = omni[adv]["rm_anova"]
            corr = " (GG)" if a["sphericity_violated"] else ""
            df = f"{a['df1']}, {a['df2']}" if not a["sphericity_violated"] else \
                f"{fnum(a['eps_gg'] * a['df1'], 2)}, {fnum(a['eps_gg'] * a['df2'], 2)}"
            rows.append([lab + (" (log s)" if dv == "rt_s" else ""), "RM ANOVA" + corr, f"$F({df})={fnum(a['F'], 2)}$",
                         fmt_p(a["p_reported"], True), f"$\\eta^2_p={fprop(a['partial_eta2'], 3)}$",
                         decision(a["p_reported"])])
    rows.append(["__MIDRULE__"])
    b = overall["binomial_detection_vs_chance"]
    rows.append(["Detection vs.\\ chance (.5)", "Binomial", f"{b['k']}/{b['n']} = {fprop(b['k'] / b['n'], 2, True)}",
                 fmt_p(b["p_one_sided"], True),
                 f"CI [{fprop(b['ci95_two_sided'][0], 2, True)}, {fprop(b['ci95_two_sided'][1], 2, True)}]",
                 decision(b["p_one_sided"])])
    w = overall["wilcoxon_agree_correct_vs_wrong"]
    rows.append(["Agreement, correct vs.\\ wrong", "Wilcoxon", f"$z={fnum(w['z'], 2)}$",
                 fmt_p(w["p"], True), f"$r={fprop(w['r'], 2)}$", decision(w["p"])])
    write_tex("tab_tests", "@{}lllccc@{}", hdr, rows,
              [f"N = {N}; $\\alpha$ = .05. Friedman and Cochran's $Q$ are the primary tests; RM ANOVA is a parametric "
               "companion (GG = Greenhouse--Geisser corrected when Mauchly's test was significant). "
               "Kendall's $W$ = $\\chi^2/(N(k-1))$; $\\eta^2_Q = Q/(N(k-1))$. The binomial test pools trials across participants."])

    # post hoc
    sig = [dv for dv in posthoc if posthoc[dv]["omnibus_significant"]]
    hdr = ["Measure", "Pair", "Mdn diff", "$z$", "$p$", "$p_{\\mathrm{Holm}}$", "$r$"]
    rows = []
    if not sig:
        rows.append([f"\\multicolumn{{7}}{{l}}{{No omnibus test was significant at $\\alpha$ = .05; "
                     "pairwise tests are exploratory (see results.md).}"])
    for dv in sig:
        for r in posthoc[dv]["pairs"]:
            rows.append([tex_esc(DVS[dv][0]), r["pair"].replace("-", "--"), fnum(r["median_diff"], 2, True),
                         fnum(r["z"], 2, True), fmt_p(r["p"], True), fmt_p(r["p_holm"], True),
                         fnum(r["r"], 2, True) if np.isfinite(r["r"]) else tex_esc(r["note"] or "--")])
    write_tex("tab_posthoc", "llccccc", hdr, rows,
              ["Wilcoxon signed-rank, zero\\_method = zsplit, normal approximation; $r = |z|/\\sqrt{N}$; "
               "Holm correction within each measure over 6 pairs. Exploratory."])

    # demographics
    pretty = {"ageRange": "Age", "gender": "Gender", "education": "Education", "socialMediaUse": "Social media use",
              "labelExposure": "Prior exposure to fact-check labels"}
    catlab = {"man": "Man", "woman": "Woman", "(blank)": "Not answered", "graduate": "Graduate degree",
              "bachelors": "Bachelor's degree", "prefer not": "Prefer not to say", "daily": "Daily",
              "several daily": "Several times a day", "sometimes": "Sometimes", "often": "Often",
              "rarely": "Rarely", "never": "Never"}
    catorder = {"gender": ["woman", "man", "(blank)"], "education": ["bachelors", "graduate", "prefer_not"],
                "socialMediaUse": ["daily", "several_daily"], "labelExposure": ["never", "rarely", "sometimes", "often"]}

    def ordered(k, counts):
        o = catorder.get(k)
        return sorted(counts.items(), key=(lambda kv: (o.index(kv[0]) if kv[0] in o else len(o), str(kv[0]))) if o else None)

    hdr = ["Characteristic", "Category", "$n$ (\\%)"]
    rows = []
    n = sum(next(iter(exitres["demographics"].values())).values()) if exitres["demographics"] else 0
    for k, counts in exitres["demographics"].items():
        first = True
        for cat, cnt in ordered(k, counts):
            rows.append([pretty.get(k, k) if first else "", (lambda c: tex_esc(catlab.get(c, c)).replace("-", "--"))(str(cat).replace("_", " ")),
                         f"{cnt} ({100 * cnt / n:.0f}\\%)"])
            first = False
    rows.append(["__MIDRULE__"])
    first = True
    for c in CONDS:
        cnt = exitres["preference"]["counts"][c]
        rows.append(["Preferred interface" if first else "", cond_hdr_tex(c), f"{cnt} ({100 * cnt / n:.0f}\\%)"])
        first = False
    n_none = n - sum(exitres["preference"]["counts"][c] for c in CONDS)
    if n_none:
        rows.append(["", "No preference", f"{n_none} ({100 * n_none / n:.0f}\\%)"])
    write_tex("tab_demographics", "llr", hdr, rows, [f"N = {n} completed, non-pilot participants (exit survey)."])

    # process
    hdr = ["Measure"] + [cond_hdr_tex(c) for c in CONDS]
    fs = proc["factsheet_by_condition"]
    rows = [["Fact sheet opened, trials"] + [f"{fs[c]['k']}/{fs[c]['n']} ({100 * fs[c]['rate']:.0f}\\%)" for c in CONDS],
            ["Fact sheet opened, participants"] + [f"{fs[c]['participants_any']}/{N}" for c in CONDS]]
    wy = proc["why_opening_C"]
    rows.append(["\\emph{Why?} panel opened, trials"] + ["--", "--", f"{wy['k']}/{wy['n']} ({100 * wy['rate']:.0f}\\%)", "--"])
    rows.append(["\\emph{Why?} panel opened, participants"] + ["--", "--", f"{wy['participants_any']}/{wy['n_participants']}", "--"])
    write_tex("tab_process", "l" + "c" * 4, hdr, rows)

    def fisher_row(lab, f):
        t = f["table"]
        o_c, o_i = t["opened"]["correct"], t["opened"]["incorrect"]
        n_c, n_i = t["not_opened"]["correct"], t["not_opened"]["incorrect"]
        return [lab, f"{o_c}/{o_c + o_i}", f"{n_c}/{n_c + n_i}", fnum(f["odds_ratio"], 2, True) if np.isfinite(f["odds_ratio"]) else "--",
                fmt_p(f["p"], True)]

    hdr2 = ["Trials", "Correct, opened", "Correct, not opened", "OR", "$p$"]
    rows2 = [fisher_row("Fact sheet, wrong-label trials (all conditions)", proc["fisher_factsheet_wrong_trials"]),
             fisher_row("Fact sheet, all trials", proc["fisher_factsheet_all_trials"]),
             fisher_row("\\emph{Why?} panel, wrong-label trials (\\textsf{C})", proc["fisher_why_wrong_trials_C"]),
             fisher_row("\\emph{Why?} panel, all trials (\\textsf{C})", proc["fisher_why_all_trials_C"])]
    write_tex("tab_process_fisher", "lcccc", hdr2, rows2,
              ["Correct = agreed with a correct AI label or rejected a wrong one. Trials are nested in participants; "
               "Fisher tests treat them as independent and are descriptive. OR = sample odds ratio (Inf if a cell is 0)."])


# --------------------------------------------------------------------------
# Figures
# --------------------------------------------------------------------------
def make_figures(cell, trials, pp, results, N):
    """All plotting lives in plots.py; it only reads the computed results."""
    from plots import make_figures as _make_figures
    _make_figures(cell, trials, pp, jsonable(results), N, FIG, seed=SEED, nboot=NBOOT)


# --------------------------------------------------------------------------
# Markdown report
# --------------------------------------------------------------------------
def write_md(cell, desc, omni, posthoc, overall, proc, alpha_res, hyps, timing, chk, N, excl_log):
    L = MD
    L.append("# User study results (auto-generated)\n")
    L.append("Generated by `userstudy/analysis/analyze.py`. Do not edit by hand; rerun the script.\n")
    L.append("## Sample and data checks\n")
    L.append(f"- N = {N} completed, non-pilot participants; {RESULTS['meta']['n_trials']} trials; "
             f"{RESULTS['meta']['n_surveys']} part surveys.")
    L.append(f"- Exclusions applied by the script: {', '.join(excl_log) if excl_log else 'none (input already filtered)'}.")
    if RESULTS["meta"]["condition_orders"]:
        L.append(f"- Condition orders used: {RESULTS['meta']['condition_orders']}.")
    if RESULTS["meta"]["duration_min"]:
        d = RESULTS["meta"]["duration_min"]
        L.append(f"- Session duration (min): Mdn {d['median']:.1f}, range {d['min']:.1f}–{d['max']:.1f}.")
    L.append(f"- Consistency checks: `{json.dumps(jsonable(chk))}`")
    L.append("\n**Power / design caveats.** N = {} is below the planned sample (10 minimum / 32 target). Each "
             "participant × condition cell has only 2 trials (1 correct-label, 1 wrong-label), so per-condition "
             "appropriate reliance takes only the values 0, .5 and 1 and the rejection/acceptance measures are single "
             "0/1 observations. Tests have low power: non-significant results are not evidence of no effect. "
             "Post hoc tests are exploratory.\n".format(N))
    L.append("### Decision-time handling\n")
    L.append(f"- {timing['decision_time_definition']}.")
    L.append(f"- {timing['rule']}. Flagged: {timing['n_flagged']}/{timing['n_trials']} trials "
             f"({timing['n_over_120s']} over 120 s, {timing['n_hidden']} with tab hidden).")
    for f in timing["flagged"]:
        L.append(f"  - pid {f['pid']}, condition {f['condition']}: {f['decision_s']} s (raw {f['raw_s']} s, hidden count {f['hidden_count']})")
    L.append(f"- {timing['handling']}\n")

    # descriptives
    L.append("## 1. Descriptives per condition\n")
    rows = []
    for dv in list(DVS) + ["rt_s_clean"]:
        lab = DVS[dv][0] if dv in DVS else "Decision time, flagged trials removed (s)"
        for c in CONDS:
            d = desc[dv][c]
            rows.append(dict(Measure=lab, Cond=CFULL[c], n=d["n"], M=fnum(d["mean"]), SD=fnum(d["sd"]),
                             Mdn=fnum(d["median"]), IQR=f"{fnum(d['q1'])}–{fnum(d['q3'])} ({fnum(d['iqr'])})",
                             Min=fnum(d["min"]), Max=fnum(d["max"]),
                             CI95=f"[{fnum(d['ci95_boot'][0])}, {fnum(d['ci95_boot'][1])}]"))
    L.append(md_table(pd.DataFrame(rows)))
    L.append("\nCI95 = percentile bootstrap of the mean over participants.\n")

    L.append("### Overall (pooled over conditions)\n")
    po = overall["pooled"]
    ppd = overall["per_participant"]
    L.append(f"- Appropriate reliance: {po['reliance']['k']}/{po['reliance']['n']} trials = {po['reliance']['rate']:.3f}; "
             f"per participant M = {ppd['reliance']['mean']:.3f} (SD {ppd['reliance']['sd']:.3f}), range {ppd['reliance']['min']:.3f}–{ppd['reliance']['max']:.3f}.")
    L.append(f"- Wrong-label detection (rejection): {po['detection']['k']}/{po['detection']['n']} = {po['detection']['rate']:.3f}; "
             f"per participant M = {ppd['detection']['mean']:.3f} (SD {ppd['detection']['sd']:.3f}).")
    L.append(f"- Agreement with correct labels (appropriate acceptance): {po['correct_acceptance']['k']}/{po['correct_acceptance']['n']} = "
             f"{po['correct_acceptance']['rate']:.3f}; underreliance (rejecting correct labels) = {po['underreliance']['rate']:.3f}.")
    L.append(f"- Agreement with wrong labels (overreliance): {po['overreliance']['k']}/{po['overreliance']['n']} = {po['overreliance']['rate']:.3f}.")
    b = overall["binomial_detection_vs_chance"]
    L.append(f"- Exact binomial test, detection > .5: k = {b['k']}, n = {b['n']}, one-sided p = {fmt_p(b['p_one_sided'])}; "
             f"two-sided 95% Clopper–Pearson CI [{b['ci95_two_sided'][0]:.3f}, {b['ci95_two_sided'][1]:.3f}]. {b['note']}")
    w = overall["wilcoxon_detection_vs_0_5_per_participant"]
    L.append(f"- Per-participant detection rate vs .5 (one-sided Wilcoxon, zsplit): z = {fnum(w['z'])}, p = {fmt_p(w['p'])}, "
             f"n = {w['n']} ({w['n_nonzero']} non-zero differences). {w['note']}")
    w = overall["wilcoxon_agree_correct_vs_wrong"]
    L.append(f"- Agreement on correct vs wrong labels, per participant (Wilcoxon, two-sided, zsplit): Mdn diff = {fnum(w['median_diff'])}, "
             f"z = {fnum(w['z'])}, p = {fmt_p(w['p'])}, r = {fnum(w['r'])}, n = {w['n']}. {w['note']}")
    L.append(f"- Pooled agreement table (rows: AI label correct?; cols: agreed?): {overall['pooled_agreement_table']}\n")

    # omnibus
    L.append("## 2. Omnibus tests across A–D\n")
    rows = []
    for dv in FRIEDMAN_DVS + ["rt_s_clean"]:
        f = omni[dv]["friedman"]
        lab = DVS[dv][0] if dv in DVS else "Decision time, flagged removed"
        rows.append(dict(Measure=lab, n=f["n"], chi2=fnum(f["chi2"]), df=f["df"], p=fmt_p(f["p"]), W=fnum(f["W"], 3),
                         Decision="reject" if np.isfinite(f["p"]) and f["p"] < ALPHA else "fail to reject", Note=f["note"]))
    L.append("### Friedman + Kendall's W\n")
    L.append(md_table(pd.DataFrame(rows)))
    L.append("\n### Cochran's Q (binary outcomes)\n")
    rows = []
    for dv in COCHRAN_DVS:
        q = omni[dv]["cochran"]
        rows.append(dict(Measure=DVS[dv][0], n=q["n"], Q=fnum(q["Q"]), df=q["df"], p=fmt_p(q["p"]), eta_Q=fnum(q["eta_Q"], 3),
                         successes_by_condition=q.get("col_sums", ""), Note=q["note"]))
    L.append(md_table(pd.DataFrame(rows)))
    L.append("\n### One-way repeated-measures ANOVA (parametric companion)\n")
    rows = []
    for dv in ANOVA_DVS + ["log_rt_clean"]:
        a = omni[dv]["rm_anova"]
        lab = DVS[dv][0] if dv in DVS else {"log_rt": "Decision time (log s)", "log_rt_clean": "Decision time (log s), flagged removed"}[dv]
        rows.append(dict(Measure=lab, n=a["n"], F=f"F({a['df1']},{a['df2']}) = {fnum(a['F'])}", p=fmt_p(a["p"]),
                         eta_p2=fnum(a["partial_eta2"], 3),
                         Shapiro=f"W = {fnum(a['shapiro_W'], 3)}, p = {fmt_p(a['shapiro_p'])}",
                         Mauchly=(f"W = {fnum(a['mauchly_W'], 3)}, chi2({a['mauchly_df']}) = {fnum(a['mauchly_chi2'])}, p = {fmt_p(a['mauchly_p'])}"
                                  if np.isfinite(a.get("mauchly_p", np.nan)) else a.get("mauchly_note", "n/a")),
                         eps_GG=fnum(a["eps_gg"], 3), eps_HF=fnum(a["eps_hf"], 3), p_GG=fmt_p(a["p_gg"]),
                         statsmodels_F_match=a.get("statsmodels_agrees")))
    L.append(md_table(pd.DataFrame(rows)))
    L.append("\nMauchly's test computed from orthonormal Helmert contrasts; GG/HF epsilons computed manually. "
             "With n − 1 = {} and k − 1 = 3 the test has very low power, so GG-corrected p is also reported. "
             "Shapiro–Wilk is on the n × k residuals of the additive subject + condition model.\n".format(N - 1))

    # posthoc
    L.append("## 3. Post hoc pairwise Wilcoxon (exploratory, Holm within measure)\n")
    sig = [dv for dv in posthoc if posthoc[dv]["omnibus_significant"]]
    L.append(f"Measures with a significant omnibus test: {', '.join(DVS[d][0] for d in sig) if sig else 'none'}. "
             "All pairs are listed for completeness; treat as exploratory.\n")
    rows = []
    for dv in posthoc:
        for r in posthoc[dv]["pairs"]:
            rows.append(dict(Measure=DVS[dv][0], Pair=r["pair"], n=r["n"], nonzero=r["n_nonzero"], Mdn_diff=fnum(r["median_diff"]),
                             z=fnum(r["z"]), p=fmt_p(r["p"]), p_Holm=fmt_p(r["p_holm"]), r=fnum(r["r"]), Note=r["note"]))
    L.append(md_table(pd.DataFrame(rows)))

    # reliability
    L.append("\n## 4. Internal reliability (Jian 12 items, scored)\n")
    a = alpha_res
    L.append(f"- Pooled over all rows: alpha = {fnum(a['pooled']['alpha'], 3)} (rows = {a['pooled']['n']}). {a['note']}")
    for c in CONDS:
        L.append(f"- {CFULL[c]}: alpha = {fnum(a['per_condition'][c]['alpha'], 3)} (n = {a['per_condition'][c]['n']})")
    L.append(f"- Distrust items 1–5 (reverse-scored), pooled: alpha = {fnum(a['distrust_items_1_5_pooled']['alpha'], 3)}; "
             f"trust items 6–12, pooled: alpha = {fnum(a['trust_items_6_12_pooled']['alpha'], 3)}.\n")

    # process
    L.append("## 5. Process measures (exploratory)\n")
    for c in CONDS:
        f = proc["factsheet_by_condition"][c]
        L.append(f"- Fact sheet opened in {CFULL[c]}: {f['k']}/{f['n']} trials ({100 * f['rate']:.0f}%); "
                 f"{f['participants_any']}/{N} participants at least once.")
    f = proc["factsheet_friedman"]
    L.append(f"- Friedman on per-participant fact-sheet opening rate across conditions: chi2({f['df']}) = {fnum(f['chi2'])}, "
             f"p = {fmt_p(f['p'])}, W = {fnum(f['W'], 3)}. {f['note']}")
    wy = proc["why_opening_C"]
    L.append(f"- \"Why?\" opened in C: {wy['k']}/{wy['n']} trials ({100 * wy['rate']:.0f}%); {wy['participants_any']}/{wy['n_participants']} "
             f"participants at least once; factor details expanded on {wy['factors_expanded_trials']} trial(s).")
    for key, lab in [("fisher_factsheet_wrong_trials", "Fact sheet × correct, wrong-label trials"),
                     ("fisher_factsheet_all_trials", "Fact sheet × correct, all trials"),
                     ("fisher_why_wrong_trials_C", "Why? × correct, wrong-label trials in C"),
                     ("fisher_why_all_trials_C", "Why? × correct, all trials in C")]:
        fx = proc[key]
        t = fx["table"]
        L.append(f"- {lab}: opened → {t['opened']['correct']} correct / {t['opened']['incorrect']} incorrect; "
                 f"not opened → {t['not_opened']['correct']} correct / {t['not_opened']['incorrect']} incorrect; "
                 f"OR = {fnum(fx['odds_ratio'])}, Fisher p = {fmt_p(fx['p'])}. {fx['note']}")
    cc = proc["confidence_correct_vs_incorrect"]
    tl = cc["trial_level"]
    L.append(f"- Confidence on correct decisions: M = {fnum(tl['correct']['mean'])} (SD {fnum(tl['correct']['sd'])}, n = {tl['correct']['n']} trials); "
             f"incorrect: M = {fnum(tl['incorrect']['mean'])} (SD {fnum(tl['incorrect']['sd'])}, n = {tl['incorrect']['n']}). "
             + (f"Mann–Whitney U = {fnum(tl['mannwhitney']['U'], 1)}, p = {fmt_p(tl['mannwhitney']['p'])} (trial level, descriptive)." if tl["mannwhitney"] else ""))
    if cc["per_participant_wilcoxon"]:
        w = cc["per_participant_wilcoxon"]
        L.append(f"- Per participant (those with both correct and incorrect trials, n = {w['n_with_both']}): Mdn diff (correct − incorrect) = "
                 f"{fnum(w['median_diff'])}, z = {fnum(w['z'])}, p = {fmt_p(w['p'])}, r = {fnum(w['r'])}. {w['note']}")
    L.append("\n### Order / position check (by part 1–4, collapsed over condition)\n")
    rows = []
    for dv, o in proc["order_effects"].items():
        f = o["friedman"]
        lab = {"reliance": "Appropriate reliance", "trust": "Trust", "log_rt": "Decision time (log s)"}[dv]
        rows.append(dict(Measure=lab, **{f"Part {b} M (SD)": f"{fnum(o['by_block'][b]['mean'])} ({fnum(o['by_block'][b]['sd'])})" for b in [1, 2, 3, 4]},
                         Friedman=f"chi2({f['df']}) = {fnum(f['chi2'])}, p = {fmt_p(f['p'])}, W = {fnum(f['W'], 3)}"))
    L.append(md_table(pd.DataFrame(rows)))

    # exit
    ex = RESULTS["exit"]
    L.append("\n## 6. Exit survey\n")
    for k, v in ex["demographics"].items():
        L.append(f"- {k}: " + ", ".join(f"{a} = {b}" for a, b in v.items()))
    p = ex["preference"]
    L.append(f"- Preferred condition: " + ", ".join(f"{CFULL[c]} = {p['counts'][c]}" for c in CONDS) +
             f". Chi-square GOF vs uniform: chi2({p['df']}) = {fnum(p['chi2'])}, p = {fmt_p(p['p'])}; "
             f"exact multinomial p = {fmt_p(p['exact_multinomial_p'])}. {p['note']}")
    L.append("\n### Open-ended comments (verbatim)\n")
    if ex["comments"]:
        for c in ex["comments"]:
            L.append(f"- pid {c['pid']}: \"{c['comment']}\"")
    else:
        L.append("- (none)")
    L.append(f"\n{N - len(ex['comments'])} of {N} participants left the comment field blank.\n")

    # hypotheses
    L.append("## 7. Hypothesis decisions (alpha = .05)\n")
    rows = [dict(ID=h["id"], H0=h["h0"], Test=h["test"], Statistic=h["statistic"], p=fmt_p(h["p"]), Effect=h["effect"],
                 n=h["n"], Decision=h["decision"], Parametric_check=h.get("parametric_check", "")) for h in hyps]
    L.append(md_table(pd.DataFrame(rows)))
    L.append("\nPrimary tests are non-parametric (Friedman / Cochran's Q) because outcomes are ordinal or bounded "
             "and N is small; RM ANOVA results are given as a robustness check.\n")
    L.append("## Output files\n")
    for pth in sorted(TAB.glob("*.tex")) + sorted(FIG.glob("*.pdf")):
        L.append(f"- `{pth.relative_to(ROOT) if pth.is_relative_to(ROOT) else pth}`")
    OUT_MD.write_text("\n".join(L).replace("p = <", "p < ") + "\n")


if __name__ == "__main__":
    main()
