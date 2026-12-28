"""Create a simulated year of quality audits. All names and records are made up.

Assumption built into the simulation: the chance of an error falls in the
second half of the year, after five SOPs are introduced one by one.
Run:  python generate_data.py
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)
OUT = Path(__file__).parent / "data"
OUT.mkdir(exist_ok=True)

AGENTS = [f"Agent {i:02d}" for i in range(1, 13)]
SKILL = dict(zip(AGENTS, [0.7, 0.8, 0.85, 0.9, 0.95, 1.0, 1.0, 1.05, 1.1, 1.2, 1.45, 1.6]))
QUEUES = {"Listings": 0.35, "Orders": 0.30, "Inventory": 0.20, "Pricing": 0.15}
# root cause: (relative weight, points lost, month its SOP went live or None)
CAUSES = {
    "Wrong or missing attribute": (30, 15, 4),
    "Case notes incomplete": (22, 10, 5),
    "SLA step missed": (14, 15, 6),
    "Wrong category or tag": (11, 10, 7),
    "Escalated to wrong team": (8, 20, 8),
    "Price or stock mismatch": (6, 25, None),
    "Duplicate case not merged": (5, 10, None),
    "Tone or template issue": (4, 5, None),
}
BASE_ERROR_RATE = 0.27

rows, n = [], 0
for month in range(1, 13):
    first = date(2025, month, 1)
    days = ((date(2025 + month // 12, month % 12 + 1, 1)) - first).days
    weights = {c: w * (0.45 if sop and month > sop else 1.0) for c, (w, _, sop) in CAUSES.items()}
    drop = sum(weights.values()) / sum(w for w, _, _ in CAUSES.values())
    for _ in range(random.randint(500, 600)):
        n += 1
        agent = random.choice(AGENTS)
        errors = []
        if random.random() < min(0.9, BASE_ERROR_RATE * drop * SKILL[agent]):
            errors = [random.choices(list(weights), list(weights.values()))[0]]
        lost = sum(CAUSES[e][1] for e in errors)
        rows.append({
            "audit_id": f"QA-{n:05d}",
            "audit_date": (first + timedelta(days=random.randrange(days))).isoformat(),
            "agent": agent,
            "queue": random.choices(list(QUEUES), list(QUEUES.values()))[0],
            "score": 100 - lost,
            "has_error": int(bool(errors)),
            "root_cause": errors[0] if errors else "",
        })

rows.sort(key=lambda r: r["audit_date"])
with open(OUT / "audits.csv", "w", newline="") as f:
    w = csv.DictWriter(f, rows[0].keys())
    w.writeheader()
    w.writerows(rows)
with open(OUT / "sop_log.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["root_cause", "sop_live_from"])
    for c, (_, _, sop) in CAUSES.items():
        if sop:
            w.writerow([c, date(2025, sop + 1, 1).isoformat()])
print(f"{len(rows)} audits written")
