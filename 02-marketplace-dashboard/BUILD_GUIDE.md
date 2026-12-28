# Build this dashboard

## Looker Studio

1. Upload both CSV files to Google Sheets and add each as a data source.
2. In the `daily_account` source, add these fields:
   - **Listing rate %**: `SUM(live_skus) / SUM(total_skus)` (Percent)
   - **ACoS**: `SUM(ad_spend) / SUM(ad_sales)` (Percent)
   - **ROAS**: `SUM(ad_sales) / SUM(ad_spend)` (Number)
   - **Phase**: `CASE WHEN date < DATE "2025-09-11" THEN "1 Before" WHEN date < DATE "2025-09-26" THEN "2 Clean-up" ELSE "3 After" END`
3. Add the charts:

| Chart | Source | Dimension | Metric |
|---|---|---|---|
| Table, before and after | daily_account | Phase | Listing rate %, Average buy_box_share, ACoS, ROAS |
| Time series | daily_account | date | Listing rate % |
| Time series | daily_account | date | sales |
| Bar chart | skus | block_reason | Record count. Filter out blank block_reason |
| Table, stock risk | skus | sku, category | days_of_cover. Filter: status_at_end is Live, days_of_cover under 14 |
| Table, still blocked | skus | sku, block_reason | Filter: status_at_end is not Live |

4. Share > Manage access > Anyone with the link can view.

## Power BI

```DAX
Listing Rate = DIVIDE(SUM(daily_account[live_skus]), SUM(daily_account[total_skus]))
ACoS = DIVIDE(SUM(daily_account[ad_spend]), SUM(daily_account[ad_sales]))
ROAS = DIVIDE(SUM(daily_account[ad_sales]), SUM(daily_account[ad_spend]))
Stock Risk SKUs = CALCULATE(COUNTROWS(skus), skus[status_at_end] = "Live", skus[days_of_cover] < 14)
Phase = SWITCH(TRUE(), daily_account[date] < DATE(2025,9,11), "1 Before", daily_account[date] < DATE(2025,9,26), "2 Clean-up", "3 After")
```

Phase is a calculated column. The others are measures.

## Check your numbers

Listing rate is 35.8% on 1 September and 94.7% on 30 September. Stock Risk SKUs is 610. Another 107 SKUs are still not live.
