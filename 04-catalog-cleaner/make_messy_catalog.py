"""Create a deliberately messy, made-up product catalog for clean_catalog.py.

Also writes answer_key.csv (every fault planted) so the cleaner can be checked.
"""
import csv
import random
from pathlib import Path

random.seed(11)
OUT = Path(__file__).parent / "input"
OUT.mkdir(exist_ok=True)
ITEMS = {"Kitchen": ["Steel Water Bottle", "Glass Storage Jar", "Silicone Spatula", "Bamboo Chopping Board"],
         "Beauty": ["Vitamin C Serum", "Aloe Face Gel", "Rose Body Lotion", "Charcoal Face Mask"],
         "Pets": ["Dog Chew Toy", "Cat Scratching Pad", "Pet Grooming Brush", "Travel Pet Bowl"],
         "Sports": ["Yoga Mat", "Resistance Band", "Skipping Rope", "Foam Roller"]}
BRANDS = ["Northleaf", "Marlo", "Kindred", "Tavi", "Osprey Lane"]
COLOURS = ["Black", "White", "Blue", "Green", "Pink"]

rows, key, combos = [], [], set()
while len(rows) < 1150:
    cat = random.choice(list(ITEMS))
    item, brand, col, pack = random.choice(ITEMS[cat]), random.choice(BRANDS), random.choice(COLOURS), random.randint(1, 6)
    if (item, brand, col, pack) in combos:
        continue
    combos.add((item, brand, col, pack))
    cost = round(random.uniform(3, 30), 2)
    rows.append({"sku": f"SKU-{len(rows)+1:04d}", "title": f"{brand} {item} {col} Pack of {pack}", "brand": brand,
                 "category": cat, "colour": col, "price": f"{cost * random.uniform(1.6, 2.4):.2f}", "cost": f"{cost:.2f}"})

picks = random.sample(range(len(rows)), 300)
def plant(n, kind, change):
    for _ in range(n):
        r = rows[picks.pop()]
        change(r)
        key.append((r["sku"], kind))
plant(45, "missing_attribute", lambda r: r.update({random.choice(["brand", "colour", "category"]): random.choice(["", "N/A", " "])}))
plant(14, "price_missing", lambda r: r.update(price=random.choice(["", "TBC"])))
plant(16, "price_below_cost", lambda r: r.update(price=f"{float(r['cost']) * 0.6:.2f}"))
plant(12, "price_outlier", lambda r: r.update(price=f"{float(r['price']) * 100:.2f}"))
# harmless formatting mess: should be tidied, not reported as a fault
for _ in range(90):
    r = rows[picks.pop()]
    r.update(title="  " + r["title"].upper().replace(" ", "  "), price="$" + r["price"])
# near-duplicate listings: same product under a new SKU
for i in range(50):
    src = rows[picks.pop()]
    new = {**src, "sku": f"SKU-{len(rows)+1:04d}", "title": src["title"].lower().replace("pack of", "- pack of")}
    rows.append(new)
    key.append((new["sku"], "duplicate"))
random.shuffle(rows)
for name, head, data in (("messy_catalog.csv", list(rows[0]), [list(r.values()) for r in rows]), ("answer_key.csv", ["sku", "issue"], key)):
    with open(OUT / name, "w", newline="") as f:
        w = csv.writer(f); w.writerow(head); w.writerows(data)
print(len(rows), "rows,", len(key), "faults planted")
