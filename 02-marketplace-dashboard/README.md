# Marketplace performance dashboard

**Problem.** Only about a third of a seller's catalog is live, and nobody can see which blockers to clear first.

**Data.** One made-up seller account: 2,000 SKUs over 30 days. That covers 10 days before, a 15-day clean-up and 5 days after. `python generate_data.py` recreates it. The recovery is an assumption written into the simulation, not a measured result.

- `data/skus.csv`: one row per SKU, with why it was blocked, when it was fixed and days of stock left.
- `data/daily_account.csv`: one row per day, with listing rate, Buy Box share, sales and ads.

**What the sample shows**

- Listing rate goes from 36% to 95%.
- ACoS (ad spend divided by ad sales) falls from 32% to 23%.
- Missing attributes are the biggest blocker: 497 of 1,285 blocked SKUs.
- By day 30, 610 live SKUs have under 14 days of stock, so restocking is the next job.

See [BUILD_GUIDE.md](BUILD_GUIDE.md) to rebuild the dashboard.
