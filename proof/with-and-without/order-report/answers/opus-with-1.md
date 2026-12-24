Plan for fct_order_report. It is not ready to build: sales_channel may have no data, and four definitions need your decision. I saw only the first 10 rows of each table and ran no queries on the full tables.

GRAIN
One row per order, from raw_orders. Expect exactly 99 rows.

FIELD MAPPING
- order_id: raw_orders.id
- order_date: raw_orders.order_date
- status: raw_orders.status (sample shows completed and returned)
- sales_channel: raw_orders.sales_channel. BLOCKED: blank in all 10 sample rows
- customer_name: raw_customers.first_name + space + last_name. last_name already holds an initial ("P."), so don't shorten it or add a full stop
- region: raw_customer_regions.region, one row chosen per order (question 2)
- amount_paid: sum of raw_payments.amount per order, divided by 100 if the amounts are cents (question 3)
- used_coupon: true if any payment on the order has payment_method = coupon, otherwise false
- is_first_order: the customer's earliest order_date, ties broken by lowest order id

JOINS
- Payments: 113 rows for 99 orders, and order 9 has two. Total them per order before joining, or orders are counted twice. Left join, so unpaid orders stay with 0.
- Regions: 117 rows for 100 customers. Customers 3 and 8 each have two regions with different dates. A plain join would duplicate their orders.
- Customers: left join on user_id = raw_customers.id.

QUESTIONS FOR YOU
1. Is sales_channel filled in anywhere? If the whole column is blank, who can supply it? Otherwise the by-channel view has to be dropped for now. I would not label blanks "web" or similar.
2. Region when the order was placed, or the customer's region now? Order 2 (customer 3, 2 Jan 2018) is south at the time but east today. I suggest region at the time, so past weeks don't change. Orders placed before a customer's first assignment would then need a rule: first known region, or "unknown".
3. Are amounts in cents? They are whole numbers such as 1000 and 2300, so $10 and $23 look likely, but nothing confirms it.
4. What counts as "money taken"? Do coupons count? Order 4 was paid 2500 by coupon alone, so it is either 25 dollars or 0. Do gift cards count? Should returned orders keep their amount, or show 0? I see no refund rows in the sample.
5. Do returned orders count in the dashboard's order numbers, and can one be a "first order"? I would include them unless you say otherwise.

CHECKS BEFORE ANY SQL
- sales_channel: count of filled rows and list of distinct values. Test for empty text as well as null.
- Newest order_date. The samples are from January 2018 and no table has a load date, so check that the data is still being updated for a weekly dashboard.
- raw_orders.id and raw_customers.id are unique.
- Every order finds a customer and a region; every payment finds an order.
- No customer has two regions with the same assigned_on.
- All values of status and payment_method, plus null or negative amounts.
- After joining: still 99 rows, and total amount_paid equals the raw_payments total under the agreed rules.

NEXT STEP
Please answer questions 1 to 4 first, and have someone run the checks. Then the mapping can be signed off and the SQL written.
