"""Clean a product catalog and report what is wrong with it.

    python clean_catalog.py input/messy_catalog.csv

Writes three files to output/:
    clean_catalog.csv   rows that are safe to upload
    error_report.csv    one line per problem, with a suggested action
    summary.csv         how many of each problem
"""
import argparse
import re
from pathlib import Path

import pandas as pd

REQUIRED = ["brand", "category", "colour"]
BLANKS = {"", "n/a", "na", "none", "null", "-"}
OUTLIER_MULTIPLE = 10          # price more than 10x cost is almost always a typo


def tidy(value):
    """Trim and collapse spaces; treat N/A and friends as empty."""
    text = re.sub(r"\s+", " ", str(value)).strip()
    return "" if text.lower() in BLANKS else text


def match_key(title):
    """Reduce a title to its words so formatting differences do not hide duplicates."""
    return " ".join(sorted(re.findall(r"[a-z0-9]+", title.lower())))


def to_number(series):
    return pd.to_numeric(series.str.replace(r"[^0-9.\-]", "", regex=True), errors="coerce")


def check(raw):
    df = raw.fillna("").astype(str).apply(lambda col: col.map(tidy))
    df["title"] = df["title"].str.title().str.replace(" Of ", " of ", regex=False).str.replace(" - ", " ", regex=False)
    df["price"], df["cost"] = to_number(df["price"]), to_number(df["cost"])
    df = df.sort_values("sku", ignore_index=True)

    problems = []
    def flag(mask, issue, detail, action):
        for i in df.index[mask]:
            problems.append({"sku": df.at[i, "sku"], "issue": issue, "detail": detail(df.loc[i]), "action": action})

    for col in REQUIRED:
        flag(df[col] == "", "missing_attribute", lambda r, c=col: f"{c} is empty", f"Add {col}, then relist")
    flag(df["price"].isna(), "price_missing", lambda r: "no usable price", "Get price from the account owner")
    flag(df["price"] < df["cost"], "price_below_cost", lambda r: f"{r.price:.2f} is under cost {r.cost:.2f}", "Hold; check repricer floor")
    flag(df["price"] > df["cost"] * OUTLIER_MULTIPLE, "price_outlier", lambda r: f"{r.price:.2f} against cost {r.cost:.2f}", "Hold; likely decimal error")

    keys = df["title"].map(match_key)
    first_sku = df.groupby(keys)["sku"].transform("first")
    flag(keys.duplicated(), "duplicate", lambda r: f"same product as {first_sku[r.name]}", "Merge into the first SKU")

    report = pd.DataFrame(problems, columns=["sku", "issue", "detail", "action"])
    return df[~df["sku"].isin(report["sku"])], report


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("catalog", type=Path)
    ap.add_argument("--out", type=Path, default=Path(__file__).parent / "output")
    args = ap.parse_args()

    raw = pd.read_csv(args.catalog, dtype=str, keep_default_na=False)
    clean, report = check(raw)
    args.out.mkdir(exist_ok=True)
    clean.to_csv(args.out / "clean_catalog.csv", index=False)
    report.to_csv(args.out / "error_report.csv", index=False)
    report["issue"].value_counts().rename_axis("issue").reset_index(name="rows").to_csv(args.out / "summary.csv", index=False)
    print(f"{len(raw)} rows read, {len(clean)} clean, {report['sku'].nunique()} held back")
    print(report["issue"].value_counts().to_string())


if __name__ == "__main__":
    main()
