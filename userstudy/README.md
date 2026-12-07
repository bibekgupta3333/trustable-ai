# User study data

Downloaded from the deployed admin (`https://trustable-ai.vercel.app/api/admin/export/<file>`, `x-admin-token` header) on 2026-11-09.

| Folder | Contents |
|---|---|
| `data/` | Raw admin exports, unmodified. The refresh on 2026-11-09 contains only the 19 completed sessions; the 3 abandoned and 1 in-progress sessions from the earlier export were removed from the server. |
| `data/completed/` | Same files, filtered to completed, non-pilot sessions. **Use this folder for analysis.** |

Completed cohort: **19 participants**, all `calibrated-full-v1`, 8 trials and 4 block surveys each (152 trials, 76 surveys, 806 events, 19 exit surveys).

| File | Grain |
|---|---|
| `participants.csv` | One row per session: per-condition agreement, detection, trust, fairness, tension and frustration |
| `trials.csv` | One row per trial: condition, AI label vs ground truth, agree/detect, confidence, timing, fact-sheet/Why? use |
| `surveys.csv` | One row per part: 12 Jian trust items, 2 fairness items, tension, frustration |
| `events.csv` | Interaction log (fact sheet, Why?, factor expands, visibility) |
| `exit.csv` | Demographics, social-media use, preferred condition, comments |
| `kpis.csv` | Server-computed dashboard KPIs (already completed non-pilot only) |
| `sessions.json` | Full nested record per session |

Notes:
- The earlier export also held abandoned sessions with no data for `pid` 6 (one) and `pid` 19 (two) and an in-progress `pid` 20. They have since been deleted from the server, so `data/` and `data/completed/` now hold the same 19 sessions.
- To refresh, re-download into `data/`, then run `python3 userstudy/filter_completed.py`.
- These are participant responses. Don't commit them to a public repository.
