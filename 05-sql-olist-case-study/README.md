# SQL delivery study

**Question.** A marketplace wants fewer late deliveries. Should it start with sellers, carriers or regions?

**Data.** The public [Olist dataset](https://github.com/olist/work-at-olist-data) of Brazilian e-commerce orders, 2016 to 2018. The CSV files are not copied here. Download them from the `datasets` folder in that link.

```
pip install pandas
python run_queries.py path/to/olist_csvs
```

**Findings**

1. 6.8% of 96,470 delivered orders arrived after the promised date.
2. Late orders lose reviews: 4.29 stars on time, 3.29 when 1 to 3 days late, 2.11 when 4 to 7 days late.
3. In 72% of late orders the seller handed the parcel over on time. The delay came after that.
4. 98 of 2,970 sellers account for half of all late orders.
5. Late deliveries peaked at 12% in November 2017, 14% in February 2018 and 19% in March 2018.
6. Customers in Maranhão (MA) and Ceará (CE) see the most late deliveries, at 17% and 14%.

**Recommendation.** Start with carriers, and check whether promised dates are realistic in peak months and in the north-east. Then work with the 98 sellers.

**Method notes.** Late is measured by day, not hour. One order can include several sellers, so findings 3 and 4 count each seller in an order once. Lower review scores go with late delivery, but this data alone does not prove lateness is the only cause.

All eight queries are in `queries.sql`, and their output is in `results/`.
