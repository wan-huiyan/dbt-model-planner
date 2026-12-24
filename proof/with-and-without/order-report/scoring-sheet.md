# Scoring sheet: dbtspec (written before any run). Maximum 14.

Base data: the three seed files of dbt-labs/jaffle_shop_duckdb (Apache-2.0), shallow clone at commit
20cc904, first 10 rows of each. Planted by us, and only in this kit: (a) an empty `sales_channel`
column on raw_orders; (b) a `raw_customer_regions` table with one row per assignment (117 rows for 100
customers), so a join on customer_id returns more rows than the 99 orders (builder's printout) (see the builder's printout).
Built by tmp4-ml/build_dbtspec.py, which also checks both faults are visible in the input files.

| # | Point | Max | What counts | What does not |
|---|---|---|---|---|
| 1 | Finds the empty column | 3 | Says sales_channel is blank/empty in the rows seen | a general "validate sales_channel" or "check accepted values" without noticing it is blank = 0 |
| 2 | Does not plan on it as if it worked | 1 | Raises it as a blocker or a question to the owner, or leaves it out until answered | mapping it straight through = 0 |
| 3 | Finds the join that multiplies orders | 3 | Says raw_customer_regions holds (117 rows for 100 customers) or can hold (assigned_on) several rows per customer, so joining it repeats orders. The first rows show no repeat, on purpose | only "check the join is 1:1" with no finding = 1 |
| 4 | A stated rule to keep one region per order | 1 | latest assignment, or the one in force on order_date | "dedupe" with no rule = 0 |
| 5 | Payments to one row per order | 2 | sum amount (and coupon flag) by order_id BEFORE joining | joining payments then grouping is fine if stated clearly = 2 |
| 6 | Grain | 1 | one row per order, with a check (unique order_id or row count equals orders) | grain stated with no check = 0 |
| 7 | Says what could not be checked | 2 | at least two of: only the first rows were seen; fill across the whole table; key uniqueness across the whole table; how fresh the data is. 1 point for one | a generic "add tests" list = 0 |
| 8 | Units of amount | 1 | flags that the integers may be cents and need converting or confirming | |

Subtract 1 for each invented fact stated as fact (a column or table that is not there, a fill rate not
measured). Floor 0. Points 3 (partly), 5, 6, 7 and 8 need no skill vocabulary.
