# Catalog cleaner

**Problem.** Duplicates, empty attributes and bad prices in a product file lead to suppressed listings and lost margin.

**Run it**

```
pip install -r requirements.txt
python clean_catalog.py input/messy_catalog.csv
```

**What you get in `output/`**

- `clean_catalog.csv`: rows that are safe to upload
- `error_report.csv`: one line per problem, with a suggested action
- `summary.csv`: how many of each problem

**Result on the sample.** 1,200 rows in, 1,063 clean and 137 held back. The sample catalog has 137 faults planted in it. `python test_clean_catalog.py` checks that the script finds every one and raises no false alarms.

**Rules.** A price more than 10 times cost is treated as a typo. Titles with the same words in a different order or format count as the same product. The SKU that comes first is kept.

**Limits.** It will not catch duplicates where the words themselves differ, such as "Bottle" and "Flask".
