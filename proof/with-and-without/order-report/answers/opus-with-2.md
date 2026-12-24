Plan for fct_order_report

The model can be built, but not signed off yet. sales_channel is blank in all 10 sample orders, and half the dashboard depends on it. Region and payments also need care, because both tables can hold several rows per order or customer. I only saw row counts and 10 rows per table, so the checks below still need running.

Grain: one row per order, starting from raw_orders. Expect exactly 99 rows.

Where each field comes from
- order_id, order_date, status: raw_orders (id, order_date, status), unchanged.
- sales_channel: raw_orders.sales_channel. Blocked until we know it is filled.
- customer_name: raw_customers, joined on user_id = id. last_name already holds an initial ("P."), so use first_name + space + last_name.
- region: raw_customer_regions, reduced to one row per order before joining (question 2).
- amount_paid: raw_payments.amount, summed per order. The values look like cents, so divide by 100 once confirmed. Orders with no payment get 0.
- used_coupon: true if any payment on the order has method "coupon" and an amount above 0; otherwise false.
- is_first_order: true on the customer's earliest order by order_date, then lowest id. Work it out over all orders, before any filter.

Joins
- Payments: 113 rows for 99 orders, and order 9 has two. Total them per order first, then left join.
- Regions: 117 rows for 100 customers, with an assigned_on date, so some customers probably have several. A direct join would duplicate orders and overstate sales.
- Use left joins throughout, so no order is dropped. Show missing regions as "unknown".

Questions for you
1. Where is sales channel recorded? If the column is empty throughout, we need another source, or the channel view must be dropped from this version.
2. Should region be the one that applied on the order date, or the customer's current one? I suggest the order date, so past weeks do not change when a customer moves.
3. Is amount in cents?
4. Does "money taken" include coupons and gift cards? I suggest excluding coupons. Gift cards depend on whether their sale is already counted elsewhere.
5. How should returned orders count? I see no refunds in the samples, so their payments would still count as money taken.
6. Does raw_orders hold the full order history? The sample starts on 2018-01-01, but regions were assigned in 2017. If earlier orders are missing, is_first_order will be wrong.

Checks to run before writing SQL
- sales_channel: count of non-blank values (including empty strings), and the distinct values.
- Regions: customers with several rows, two regions on the same date, no region, or a first assigned_on after their order.
- Payments: orders with none, payments matching no order, negative amounts, and the list of methods.
- Orders: id is unique, every user_id exists in raw_customers, and the list of statuses.
- Freshness: latest order_date. Payments has no date, so its freshness cannot be checked from the table, and money can only be reported by order week.
- After joining: still 99 rows, and total amount_paid equals the total of the included payments that match an order.

Next step: run the sales_channel count first, and answer questions 1 to 6. The SQL can start after that.
