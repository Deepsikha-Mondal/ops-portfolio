"""Create simulated marketplace data for one made-up seller account.

2,000 SKUs over 30 days: 10 days of baseline, a 15-day listing clean-up,
then 5 days after. The recovery is an assumption written into the simulation.
Run:  python generate_data.py
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(7)
OUT = Path(__file__).parent / "data"
OUT.mkdir(exist_ok=True)
START, DAYS, N = date(2025, 9, 1), 30, 2000
FIX_START, FIX_DAYS = 10, 15
CATS = ["Home & Kitchen", "Health", "Beauty", "Pet Supplies", "Sports"]
REASONS = {"Missing attribute": 38, "Image rejected": 20, "Broken variation": 18,
           "Wrong category": 12, "Price error": 8, "Compliance document": 4}

skus = []
for i in range(1, N + 1):
    live_before = random.random() < 0.35
    never = (not live_before) and random.random() < 0.075
    reason = "" if live_before else random.choices(list(REASONS), list(REASONS.values()))[0]
    fixed_on = "" if live_before or never else FIX_START + min(FIX_DAYS - 1, int(random.betavariate(2, 2) * FIX_DAYS))
    velocity = round(random.lognormvariate(0.1, 0.7), 2)
    stock = int(velocity * random.choice([4, 9, 18, 30, 45, 60, 90]) * random.uniform(0.7, 1.3))
    skus.append({
        "sku": f"DEMO-{i:05d}", "category": random.choice(CATS),
        "price": round(random.uniform(9, 65), 2),
        "live_at_start": int(live_before), "block_reason": reason,
        "fixed_date": (START + timedelta(days=fixed_on)).isoformat() if fixed_on != "" else "",
        "status_at_end": "Suspended" if never and reason == "Compliance document" else ("Suppressed" if never else "Live"),
        "units_per_day": velocity, "stock_on_hand": stock,
        "days_of_cover": round(stock / velocity, 1), "_fix": fixed_on,
    })

daily = []
for d in range(DAYS):
    live = [s for s in skus if s["live_at_start"] or (s["_fix"] != "" and d >= s["_fix"])]
    rate = len(live) / N
    sales = sum(s["units_per_day"] * s["price"] for s in live) * random.uniform(0.93, 1.07)
    spend = sales * 0.115 * random.uniform(0.94, 1.06)
    ad_sales = spend / ((0.36 - 0.13 * rate) * random.uniform(0.96, 1.04))
    daily.append({
        "date": (START + timedelta(days=d)).isoformat(), "live_skus": len(live), "total_skus": N,
        "listing_rate": round(rate, 4), "buy_box_share": round(0.58 + 0.27 * rate + random.uniform(-.015, .015), 4),
        "sales": round(sales, 2), "ad_spend": round(spend, 2), "ad_sales": round(ad_sales, 2),
    })

for name, rows in (("skus.csv", skus), ("daily_account.csv", daily)):
    cols = [c for c in rows[0] if not c.startswith("_")]
    with open(OUT / name, "w", newline="") as f:
        w = csv.DictWriter(f, cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
print(f"{N} SKUs; listing rate {daily[0]['listing_rate']:.0%} -> {daily[-1]['listing_rate']:.0%}")
