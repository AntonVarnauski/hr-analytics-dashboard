"""Regenerate the static demo and check its workforce metrics. Python 3.9+."""
import argparse
import csv
import json
import math
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEAMS = ("Engineering", "Sales", "Operations", "Product", "Marketing", "People")
REGIONS = ("EMEA", "Americas", "Asia Pacific")
OPENING = (430, 286, 224, 142, 111, 75)
HIRES = (22, 19, 32, 25, 28, 21, 16, 14, 30, 31, 24, 13)
CUTS = (.36, .56, .71, .85, .94, 1)
PERIODS = {"FY": (1, 12), **{f"Q{i+1}": (3*i+1, 3*i+3) for i in range(4)}}


def simulate():
    """Reproduce the original browser demo's draws in employee ID order."""
    seed = 9301
    people = []

    def draw():
        nonlocal seed
        seed = (1664525 * seed + 1013904223) % (2**32)
        return seed / 2**32

    def hire(team, month):
        u = draw()
        region = REGIONS[0 if u < .46 else 1 if u < .79 else 2]
        people.append([len(people) + 1, team, region, month, None])

    for team, count in zip(TEAMS, OPENING):
        for _ in range(count):
            hire(team, 0)
    for month, count in enumerate(HIRES, 1):
        for person in people:
            risk = .019 if person[1] == "Sales" else .009
            if person[4] is None and draw() < risk * (1.6 if month == 8 else 1):
                person[4] = month
        for _ in range(count):
            u = draw()
            hire(next(t for t, limit in zip(TEAMS, CUTS) if u < limit), month)
    return people


def read_sql(name):
    return (ROOT / (name + ".sql")).read_text(encoding="utf-8")


def validate(db, people):
    rows = db.execute("SELECT * FROM workforce_monthly ORDER BY month").fetchall()
    if len(rows) != 12 * len(TEAMS) * len(REGIONS):
        raise ValueError("Incomplete calendar")
    previous = {}
    for m, team, area, start, hires, exits, end, avg in rows:
        key = team, area
        if start + hires - exits != end or previous.get(key, start) != start:
            raise ValueError((key, m, "Headcount reconciliation failed"))
        previous[key] = end
    query = read_sql("analysis")
    for first, last in PERIODS.values():
        for area in (None, *REGIONS):
            totals = db.execute(query, dict(first=first, last=last, region=area)).fetchall()
            pool = [p for p in people if area is None or p[2] == area]

            def expected(team=None):
                group = [p for p in pool if team is None or p[1] == team]
                def active(m):
                    return sum(h <= m < (x or 13) for _, _, _, h, x in group)
                exits = sum(first <= (p[4] or 13) <= last for p in group)
                exposure = sum(active(m-1) + active(m) for m in range(first, last+1))
                return active(last), 200 * exits * (last-first+1) / exposure

            overall, benchmark = expected()
            if len(totals) != len(TEAMS) or sum(t[4] for t in totals) != overall:
                raise ValueError("Department totals disagree")
            for row in totals:
                closing, rate = expected(row[0])
                if (row[4] != closing or not math.isclose(rate, row[6])
                        or not math.isclose(benchmark, row[7])):
                    raise ValueError((first, area, row[0], "Rate mismatch"))
    return db.execute(
        """SELECT month, department, region, opening, hires, exits, closing
           FROM workforce_monthly ORDER BY month, department, region"""
    ).fetchall()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify without writing")
    parser.add_argument("--report", choices=PERIODS, help="Print departmental CSV")
    parser.add_argument("--region", choices=REGIONS)
    args = parser.parse_args()
    people = simulate()
    db = sqlite3.connect(":memory:")
    db.executescript(read_sql("model"))
    db.executemany("INSERT INTO employment VALUES (?,?,?,?,?)", people)
    rows = validate(db, people)
    if args.report:
        first, last = PERIODS[args.report]
        cur = db.execute(read_sql("analysis"), dict(first=first, last=last, region=args.region))
        out = csv.writer(sys.stdout)
        out.writerow([c[0] for c in cur.description])
        out.writerows(cur)
        return
    page = ROOT / "index.html"
    raw = page.read_text(encoding="utf-8")
    opening = '<script id="workforce" type="application/json">'
    start = raw.index(opening) + len(opening)
    end = raw.index("</script>", start)
    payload = json.dumps(rows, separators=(",", ":"))
    updated = raw[:start] + payload + raw[end:]
    if args.check and raw != updated:
        raise SystemExit("Data out of date. Run python3 prepare.py")
    if not args.check:
        page.write_text(updated, encoding="utf-8")
    print(f"Verified {len(people)} synthetic records, {len(rows)} monthly rows and 140 scopes.")


if __name__ == "__main__":
    main()
