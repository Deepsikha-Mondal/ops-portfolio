# Build this dashboard

## Looker Studio

1. Upload `data/audits.csv` to Google Sheets. In [Looker Studio](https://lookerstudio.google.com), create a report and choose that sheet as the data source.
2. Check the field types: `audit_date` is Date, `score` and `has_error` are Number.
3. Add a calculated field called **Error rate**: `SUM(has_error) / COUNT(audit_id)`. Set its type to Percent.
4. Add the charts:

| Chart | Dimension | Metric | Settings |
|---|---|---|---|
| 3 scorecards | none | Record count, Average of score, Error rate | |
| Time series | audit_date, by month | Error rate | Start the axis at 0 |
| Bar chart | root_cause | SUM(has_error) | Sort high to low. Filter out blank root_cause |
| Bar chart | agent | Error rate | Sort high to low |
| 2 drop-down controls | queue, agent | | Put them at the top |

5. Share > Manage access > Anyone with the link can view.

## Power BI

Load both CSV files, then add these measures:

```DAX
Audits = COUNTROWS(audits)
Errors = SUM(audits[has_error])
Error Rate = DIVIDE([Errors], [Audits])
Average Score = AVERAGE(audits[score])

Cumulative Error % =
VAR ThisCount = [Errors]
VAR Causes = FILTER(ALL(audits[root_cause]), audits[root_cause] <> "")
RETURN DIVIDE(SUMX(FILTER(Causes, [Errors] >= ThisCount), [Errors]), SUMX(Causes, [Errors]))
```

For the root cause chart, use a bar chart of Errors and show Cumulative Error % in the tooltip or a table beside it. In the filter pane, exclude the blank root cause.

## Check your numbers

With no filters on, you should see 6,546 audits, 1,352 errors and an average score of 97.1. Wrong or missing attribute is the top cause, with 354.
