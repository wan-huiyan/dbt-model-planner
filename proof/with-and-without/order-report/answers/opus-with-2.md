**Plan for fct_order_report: not ready to build. Two answers are needed first, on sales channel and on what counts as money taken.**

I saw only column lists, row counts and the first 10 rows of each table, so nothing below has been checked on full data.

**Grain:** one row per order, from raw_orders. The result must have exactly 99 rows.

**Field mapping**
- order_id, order_date, status: raw_orders (id, order_date, status), unchanged.
- sales_channel: raw_orders.sales_channel. **Blocked, see question 1.**
- customer_name: raw_customers first_name + space + last_name, joined on user_id = id. In the sample, last_name is already an initial ("P.").
- region: raw_customer_regions.region, one row per order (question 3).
- amount_paid: sum of raw_payments.amount per order, divided by 100 if amounts are in cents (question 2).
- used_coupon: true if any of the order's payments has payment_method = 'coupon'; false if none.
- is_first_order: the customer's earliest order_date, with lowest order id breaking ties, as there is no time of day.

**Joins that would inflate the numbers**
- Payments: 113 rows for 99 orders, and order 9 has two. Total them per order before joining.
- Regions: 117 rows for 100 customers. Customers 3 and 8 each have two regions with different dates. A plain join would duplicate orders and double-count money.

**Questions for you**
1. Where is sales channel recorded? It is blank in all 10 sample orders. If it is blank throughout, the by-channel view cannot be built from these tables. I would not guess it from other fields.
2. What is "money taken"?
   - Are amounts in cents? They are whole numbers such as 1000 and 2300, so I assume so ($10.00, $23.00). Please confirm.
   - Do coupons and gift cards count? Order 4 was paid entirely by coupon (2500): is that $25 or $0? I suggest excluding coupons; finance should decide on gift cards.
   - Do returned orders count? Order 1 is returned but still shows a 1000 payment, and there is no refund column. I suggest keeping the row and letting the dashboard filter on status.
3. Which region: the customer's region when they ordered, or their region now? I suggest the one at order date (latest assigned_on on or before it), so past weeks don't change when a customer moves. For customer 3's order on 2 January 2018 that gives south; their current region is east.
4. Does a returned order count as a customer's first order? I assume yes.

**Checks to run before writing SQL**
1. Count filled sales_channel values, and list the distinct values of sales_channel, status, payment_method and region.
2. Confirm ids are unique in orders and customers, and every user_id finds a customer.
3. Count orders with no payment (show 0 or blank?) and payments with no matching order.
4. Count orders placed before the customer's first region date, customers with no region, and customers with two regions on the same date.
5. Find the newest order_date. The sample stops in January 2018, and a weekly dashboard needs current data.
6. After each join, confirm there are still 99 rows and that total payments match raw_payments, apart from agreed exclusions.

**Next step:** answer 1 and 2, confirm or change my suggestions in 3 and 4, and have someone run the checks. Then the SQL can be written.
