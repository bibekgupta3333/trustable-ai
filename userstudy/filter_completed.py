"""Make completed-only copies of the admin exports.

Usage:  python3 userstudy/filter_completed.py
Reads:  userstudy/data/*.csv, sessions.json (raw admin exports, all statuses)
Writes: userstudy/data/completed/ (only sessions with status=completed, isPilot=FALSE)
kpis.csv is copied as-is: the server already computes it on completed non-pilot sessions.
"""
import csv
import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
OUT = DATA / "completed"
PER_SESSION = ["participants.csv", "trials.csv", "surveys.csv", "events.csv", "exit.csv"]


def main():
    OUT.mkdir(exist_ok=True)
    with open(DATA / "participants.csv", encoding="utf-8-sig", newline="") as f:
        keep = {r["sessionId"] for r in csv.DictReader(f)
                if r["status"] == "completed" and r["isPilot"].upper() != "TRUE"}

    for name in PER_SESSION:
        with open(DATA / name, encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            rows = [r for r in reader if r["sessionId"] in keep]
            fields = reader.fieldnames
        # utf-8-sig keeps the BOM so Excel opens the files correctly, like the originals
        with open(OUT / name, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)
        print(f"{name:18} {len(rows):4} rows")

    sessions = [s for s in json.load(open(DATA / "sessions.json")) if s["sessionId"] in keep]
    json.dump(sessions, open(OUT / "sessions.json", "w"), indent=1)
    print(f"{'sessions.json':18} {len(sessions):4} sessions")
    shutil.copy(DATA / "kpis.csv", OUT / "kpis.csv")
    print(f"completed non-pilot sessions: {len(keep)}")


if __name__ == "__main__":
    main()
