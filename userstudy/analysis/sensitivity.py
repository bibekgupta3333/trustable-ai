"""Participant-aware checks for the wrong-label analyses (reviewer follow-up).

Reads data/completed/trials.csv and writes analysis/sensitivity.json.
1. Detection vs chance: per-participant rates (Wilcoxon, t test), a
   participant-level cluster bootstrap CI, and an intercept-only GEE logistic
   model (exchangeable working correlation, robust SEs).
2. Error-type adjustment: GEE logistic model of wrong-label rejection on
   condition + error type.
3. Fact sheet: GEE logistic model of wrong-label rejection on fact-sheet use.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats

ROOT = Path(__file__).resolve().parent
t = pd.read_csv(ROOT.parent / "data" / "completed" / "trials.csv")
b = lambda s: s.astype(str).str.lower().eq("true")
w = t[~b(t.isAiCorrect)].copy()
w["rej"] = b(w.detectedError).astype(int)
w["fs"] = b(w.factSheetOpened).astype(int)
w["etype"] = np.where(w.aiLabel.eq("misleading"), "false_alarm", "miss")
out = {"n_participants": int(w.pid.nunique()), "n_trials": int(len(w)), "k": int(w.rej.sum())}

# 1. detection vs chance
rate = w.groupby("pid").rej.mean()
out["per_participant"] = {"mean": rate.mean(), "sd": rate.std(ddof=1), "median": rate.median(),
                          "n_above_half": int((rate > .5).sum()), "n_at_half": int((rate == .5).sum()),
                          "n_below_half": int((rate < .5).sum())}
wt = stats.wilcoxon(rate - .5, alternative="greater", zero_method="wilcox")
tt = stats.ttest_1samp(rate, .5, alternative="greater")
out["per_participant"].update({"wilcoxon_V": float(wt.statistic), "wilcoxon_p_one_sided": float(wt.pvalue),
                               "t": float(tt.statistic), "t_df": int(len(rate) - 1), "t_p_one_sided": float(tt.pvalue)})
rng = np.random.default_rng(20261109)
pids = rate.index.to_numpy()
g = w.groupby("pid").rej.agg(["sum", "count"])
boots = []
for _ in range(10000):
    s = g.loc[rng.choice(pids, len(pids), replace=True)]
    boots.append(s["sum"].sum() / s["count"].sum())
out["cluster_bootstrap_ci"] = [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))]
gee0 = smf.gee("rej ~ 1", "pid", w, family=sm.families.Binomial(),
               cov_struct=sm.cov_struct.Exchangeable()).fit()
b0, se0 = gee0.params.iloc[0], gee0.bse.iloc[0]
expit = lambda x: 1 / (1 + np.exp(-x))
out["gee_intercept"] = {"p_hat": float(expit(b0)), "ci": [float(expit(b0 - 1.96 * se0)), float(expit(b0 + 1.96 * se0))],
                        "z": float(b0 / se0), "p_one_sided": float(1 - stats.norm.cdf(b0 / se0)),
                        "working_corr": float(gee0.model.cov_struct.dep_params)}

# 2. condition adjusted for error type
out["error_type_counts"] = {k: {c: int(v) for c, v in d.items()} for k, d in pd.crosstab(w.etype, w.condition).to_dict("index").items()}
out["rejection_by_error_type"] = {k: [int(v["sum"]), int(v["count"])] for k, v in w.groupby("etype").rej.agg(["sum", "count"]).to_dict("index").items()}
gee1 = smf.gee("rej ~ C(condition) + C(etype)", "pid", w, family=sm.families.Binomial(),
               cov_struct=sm.cov_struct.Exchangeable()).fit()
names = [n for n in gee1.params.index if n.startswith("C(condition)")]
L = np.array([[1.0 if p == n else 0.0 for p in gee1.params.index] for n in names])
wald = gee1.wald_test(L, scalar=True)
et = "C(etype)[T.miss]"
out["gee_condition_plus_errortype"] = {
    "condition_wald_chi2": float(wald.statistic), "df": len(names), "condition_p": float(wald.pvalue),
    "miss_vs_false_alarm_OR": float(np.exp(gee1.params[et])),
    "miss_OR_ci": [float(np.exp(gee1.params[et] - 1.96 * gee1.bse[et])), float(np.exp(gee1.params[et] + 1.96 * gee1.bse[et]))],
    "miss_p": float(gee1.pvalues[et]),
    "condition_ORs_vs_A": {n.split("T.")[1].rstrip("]"): float(np.exp(gee1.params[n])) for n in names}}

# 3. fact sheet, participant-aware
gee2 = smf.gee("rej ~ fs", "pid", w, family=sm.families.Binomial(),
               cov_struct=sm.cov_struct.Exchangeable()).fit()
out["gee_factsheet"] = {"OR": float(np.exp(gee2.params["fs"])),
                        "ci": [float(np.exp(gee2.params["fs"] - 1.96 * gee2.bse["fs"])), float(np.exp(gee2.params["fs"] + 1.96 * gee2.bse["fs"]))],
                        "p": float(gee2.pvalues["fs"]), "n_participants_opened_on_wrong_trial": int(w[w.fs == 1].pid.nunique())}

def clean(o):
    if isinstance(o, dict): return {k: clean(v) for k, v in o.items()}
    if isinstance(o, list): return [clean(v) for v in o]
    return round(float(o), 4) if isinstance(o, (float, np.floating)) else o
(ROOT / "sensitivity.json").write_text(json.dumps(clean(out), indent=2))
print(json.dumps(clean(out), indent=2))
