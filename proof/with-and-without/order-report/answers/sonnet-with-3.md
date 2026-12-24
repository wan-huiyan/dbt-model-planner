Plan for fct_order_report: one row per order. I only saw row counts and first rows, so nothing below is verified on the full tables.

FIELDS (start from raw_orders and keep every order)
- order_id, order_date, status: raw_orders id, order_date, status.
- sales_channel: raw_orders.sales_channel. At risk, see question 1.
- customer_name: first_name, a space, last_name (already an initial), from raw_customers, matching user_id to id.
- region: raw_customer_regions, reduced to one row per order.
- amount_paid: raw_payments.amount, summed per order before joining.
- used_coupon: true if the order has a coupon payment above zero, otherwise false.
- is_first_order: earliest order_date per user_id, ties broken by order id, worked out before any filtering.

DECISIONS NEEDED
1. Channel is blank in all 10 sample orders. Is it filled elsewhere in the table, and if not, where is it recorded? This blocks the channel view.
2. Region has 117 rows for 100 customers, so a direct join would duplicate orders and inflate money. Use region at order date (my recommendation, keeps past reports stable) or current region? Customer 3's order on 2018-01-02 is south by the first, east by the second. What should show if no region had been assigned yet?
3. Amounts such as 1000 and 2000 look like cents, though you want dollars. I would divide by 100; please confirm.
4. Do coupon and gift card payments count as money taken? I suggest excluding coupons and confirming gift cards with finance, to avoid counting them twice (at sale and at use).
5. Orders 1 and 8 are returned but have payments. Keep the amount (gross) or zero it (net)? I suggest net for "money taken", if returns are refunded.
6. Which statuses count toward order totals? Does a returned order count as a first order? I suggest keeping all rows, and counting it as first.
7. Should an order with no payment show 0 (my suggestion) or blank?

CHECKS BEFORE BUILDING
- Filled: count non-blank sales_channel values, overall and by month. Do the same for other fields used.
- Current: find the latest order_date. Samples are from 2017-2018, which would be useless for a weekly dashboard if that is also the newest data.
- Unique: id in raw_orders, raw_customers and raw_payments; customer_id plus assigned_on in regions.
- Matching: orders without a customer, region or payment, and payments without an order.
- History: does raw_orders go back to the business's first sale? If not, "first order" only means first in this data.

ACCEPTANCE TESTS
- Exactly as many rows as raw_orders (currently 99), with unique order_id.
- Total amount_paid reconciles to raw_payments under the agreed rules.
- Missing region and channel counts are reported, not silently dropped.

Next step: get answers to 1-5 and run the checks, then write the model.
