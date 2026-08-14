#!/usr/bin/env python3
"""
Build summary.csv from already-generated output CSVs.

Scans an output folder for *_success.csv / *_problem.csv pairs and writes
summary.csv there: one row per work with token counts, problem breakdown,
and success rate, plus a final TOTAL row aggregating the whole corpus.
Purely reads existing CSVs — no re-matching, so there is no need to
regenerate anything.

When a work exists in two First1k versions (grc1 and grc2), only the
grc2 version is included in summary.csv and in the corpus total.

Usage:
    python3 make_summary.py                 # summarizes Output/basic and Output/aligned
    python3 make_summary.py Output/aligned  # summarize specific folder(s)
"""
import csv
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
DEFAULT_DIRS = [BASE / "Output" / "basic", BASE / "Output" / "aligned"]


def build_summary(out_dir: Path):
    rows = []
    for spath in sorted(out_dir.glob("*_success.csv")):
        stem = spath.name[:-len("_success.csv")]
        ppath = out_dir / f"{stem}_problem.csv"
        with open(spath, encoding="utf-8", newline="") as fh:
            n_succ = sum(1 for _ in csv.reader(fh)) - 1
        n_mult = n_none = 0
        if ppath.exists():
            with open(ppath, encoding="utf-8", newline="") as fh:
                for rec in list(csv.reader(fh))[1:]:
                    if rec[2] == "multiple_matches":
                        n_mult += 1
                    elif rec[2] == "no_match":
                        n_none += 1
        total = n_succ + n_mult + n_none
        rate = f"{100 * n_succ / total:.1f}%" if total else ""
        rows.append([stem, total, n_succ, n_mult, n_none, rate])

    if not rows:
        print(f"{out_dir}: no *_success.csv files found, skipped")
        return

    # if a work has several versions, keep only the grc2 one (project uses
    # version 2 where it exists); single-version works are kept as-is
    best = {}
    for row in rows:
        work = re.sub(r"-grc\d+$", "", row[0])
        ver = int(re.search(r"-grc(\d+)$", row[0]).group(1))
        if work not in best or ver > best[work][0]:
            best[work] = (ver, row)
    dropped = [r[0] for r in rows if r is not best[re.sub(r"-grc\d+$", "", r[0])][1]]
    rows = sorted((r for _, r in best.values()), key=lambda r: r[0])
    for name in dropped:
        print(f"  dropped {name} (using the grc2 version instead)")

    # whole-corpus totals -> a final TOTAL row
    grand_total = sum(r[1] for r in rows)
    grand_succ = sum(r[2] for r in rows)
    grand_mult = sum(r[3] for r in rows)
    grand_none = sum(r[4] for r in rows)
    grand_rate = f"{100 * grand_succ / grand_total:.1f}%" if grand_total else ""
    total_row = [f"TOTAL ({len(rows)} works)", grand_total, grand_succ,
                 grand_mult, grand_none, grand_rate]

    out = out_dir / "summary.csv"
    with open(out, "w", newline="", encoding="utf-8") as fh:
        wtr = csv.writer(fh)
        wtr.writerow(["File", "TotalTokens", "Success", "MultipleMatches",
                      "NoMatch", "SuccessRate"])
        wtr.writerows(rows)
        wtr.writerow(total_row)
    print(f"{out}: {len(rows)} works, {grand_total} tokens, "
          f"overall success {grand_rate}")


def main(argv):
    dirs = [Path(a) if Path(a).is_absolute() else BASE / a for a in argv] \
        if argv else DEFAULT_DIRS
    for d in dirs:
        if d.is_dir():
            build_summary(d)
        else:
            print(f"{d}: not a folder, skipped")


if __name__ == "__main__":
    main(sys.argv[1:])
