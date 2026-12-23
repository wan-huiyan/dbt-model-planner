#!/usr/bin/env python3
"""Build a small DuckDB file of SYNTHETIC data with five faults planted in it.

    python3 examples/make_demo_db.py demo.duckdb

Planted faults, for a sheet dated 2026-12-23:
  1. analytics.orders has no `gift_message` column
  2. analytics.orders.discount_code is present but always NULL
  3. analytics.customers was last updated on 2026-10-01
  4. analytics.products has two rows for product_id 3
  5. analytics.events carries order_id on every page of a checkout, so joining
     orders repeats the revenue although the row count does not change
The orders.revenue, orders.order_date and channel columns are clean controls.
"""
import sys

import duckdb

SQL = """
CREATE SCHEMA analytics;
CREATE TABLE analytics.orders AS
  SELECT i AS order_id, 1 + i % 20 AS customer_id, 1 + i % 5 AS product_id,
         10.0 + i % 7 AS revenue, CAST(NULL AS VARCHAR) AS discount_code,
         CASE WHEN i % 3 = 0 THEN 'email' ELSE 'search' END AS channel,
         DATE '2026-12-22' - CAST(i % 30 AS INTEGER) AS order_date
  FROM range(1, 201) AS t(i);
CREATE TABLE analytics.customers AS
  SELECT i AS customer_id, 'segment_' || (i % 3) AS segment, DATE '2026-10-01' AS updated_at
  FROM range(1, 21) AS t(i);
CREATE TABLE analytics.products AS
  SELECT i AS product_id, 'product_' || i AS product_name FROM range(1, 6) AS t(i)
  UNION ALL SELECT 3, 'product_3 (old)';
CREATE TABLE analytics.events AS
  SELECT i AS event_id, i AS order_id, page
  FROM range(1, 51) AS t(i), (VALUES ('basket'), ('payment'), ('confirmation')) AS p(page);
"""


def build(path: str) -> None:
    con = duckdb.connect(path)
    con.execute(SQL)
    con.close()


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "demo.duckdb")
