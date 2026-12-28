"""Load the Olist CSVs into SQLite, run queries.sql, save each result to results/.

    python run_queries.py path/to/olist_csvs
"""
import re
import sqlite3
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
TABLES = {"orders": "olist_orders_dataset", "order_items": "olist_order_items_dataset",
          "reviews": "olist_order_reviews_dataset", "sellers": "olist_sellers_dataset",
          "customers": "olist_customers_dataset", "products": "olist_products_dataset",
          "translation": "product_category_name_translation"}
# Two helper tables used by every query.
SETUP = """
CREATE TABLE delivered AS
SELECT order_id, customer_id, order_purchase_timestamp, order_delivered_carrier_date,
       CAST(julianday(date(order_delivered_customer_date))
          - julianday(date(order_estimated_delivery_date)) AS INT) AS days_late,
       date(order_delivered_customer_date) > date(order_estimated_delivery_date) AS late,
       julianday(order_delivered_customer_date) - julianday(order_purchase_timestamp) AS delivery_days
FROM orders
WHERE order_status = 'delivered' AND order_delivered_customer_date IS NOT NULL;

-- one row per order per seller, because one order can have several sellers
CREATE TABLE seller_orders AS
SELECT i.order_id, i.seller_id, s.seller_state, d.late,
       d.order_delivered_carrier_date > MAX(i.shipping_limit_date) AS handed_over_late
FROM order_items i JOIN delivered d USING (order_id) JOIN sellers s USING (seller_id)
GROUP BY i.order_id, i.seller_id;
"""


def main(folder):
    db = sqlite3.connect(":memory:")
    for table, name in TABLES.items():
        pd.read_csv(Path(folder) / f"{name}.csv", encoding="utf-8-sig").to_sql(table, db, index=False)
    db.executescript(SETUP)
    (HERE / "results").mkdir(exist_ok=True)
    text = (HERE / "queries.sql").read_text()
    for name, question, sql in re.findall(r"-- name: (\S+)\n-- question: ([^\n]+)\n(.*?;)", text, re.S):
        out = pd.read_sql(sql, db)
        out.to_csv(HERE / "results" / f"{name}.csv", index=False)
        print(f"\n{question}\n{out.to_string(index=False)}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else HERE / "data")
