"""Regenerate the five charts of the ACM paper from the same analysis as the course report.

Same data and statistics as analyze.py; only the typeface (Linux Libertine, the acmart body
font) and the word for the independent-variable levels ("interface") differ. Usage:

    python3 userstudy/analysis/paper_figures.py <dir with LinLibertine_*.otf> <output dir>
"""
import shutil
import sys
import tempfile
from pathlib import Path

from matplotlib import font_manager

import analyze
import plots

NAMES = {"fig_reliance": "fig_reliance", "fig_overreliance": "fig_agree", "fig_trust_fairness": "fig_trust",
         "fig_factsheet": "fig_evidence", "fig_preference": "fig_pref"}


def main(font_dir: Path, out_dir: Path):
    for f in sorted(font_dir.glob("LinLibertine_*.otf")):
        font_manager.fontManager.addfont(str(f))
    plots.SERIF_OVERRIDE = "Linux Libertine O"
    plots.MATH_FONTSET = "stix"
    plots.TERM = "interface"
    plots.PDF_FONTTYPE = 3  # OpenType/CFF fonts embed cleanly only as Type 3
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        # Keep the report's figures, tables and results files untouched.
        analyze.FIG, analyze.TAB = tmp / "figures", tmp / "tables"
        analyze.OUT_JSON, analyze.OUT_MD = tmp / "results.json", tmp / "results.md"
        analyze.TAB.mkdir()
        analyze.main()
        out_dir.mkdir(parents=True, exist_ok=True)
        for src, dst in NAMES.items():
            shutil.copy(analyze.FIG / f"{src}.pdf", out_dir / f"{dst}.pdf")
            shutil.copy(analyze.FIG / f"{src}.png", out_dir / f"{dst}.png")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
