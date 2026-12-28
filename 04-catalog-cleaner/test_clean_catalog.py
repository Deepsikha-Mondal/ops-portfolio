"""Compare the error report with the list of faults that were planted."""
from pathlib import Path

import pandas as pd

from clean_catalog import check

here = Path(__file__).parent / "input"


def test_finds_every_planted_fault_and_nothing_else():
    raw = pd.read_csv(here / "messy_catalog.csv", dtype=str, keep_default_na=False)
    _, report = check(raw)
    planted = {tuple(r) for r in pd.read_csv(here / "answer_key.csv").values}
    assert set(zip(report.sku, report.issue)) == planted


if __name__ == "__main__":
    test_finds_every_planted_fault_and_nothing_else()
    print("All planted faults found, no false alarms")
