Plan for fct_order_report (one row per order, expect 99 rows)

Not ready to build. sales_channel is blank in all 10 sample orders, so half the dashboard may have no data, and four definitions need your decision. I have only seen row counts and the first 10 rows of each table; nothing below has been run on full data.

Field sources
- order_id, order_date, status: raw_orders.id, order_date, status, as they are.
- sales_channel: raw_orders.sales_channel. BLOCKED until we know it is filled.
- customer_name: raw_customers first_name + space + last_name. last_name already holds an initial ("P."), so don't shorten it.
- region: raw_customer_regions.region, one row chosen per order (question 1).
- amount_paid: sum of raw_payments.amount per order, divided by 100 if amounts are cents (questions 2 and 3).
- used_coupon: true if any payment on the order has payment_method = coupon; false if none.
- is_first_order: the customer's earliest order by order_date, then lowest id (question 4).

Joins, all left joins from raw_orders
1. raw_customers on user_id = id.
2. raw_payments has 113 rows for 99 orders (order 9 has two). Total it to one row per order before joining, or orders repeat.
3. raw_customer_regions has 117 rows for 100 customers, so some customers have several. A plain join would repeat their orders and inflate both counts and money. Reduce it to one region per order first.

Questions for you
1. If a customer changed region, should an order show the region on the order date, or the current one? I suggest the order date, so past weeks don't change. Orders placed before the first assignment would show "unknown".
2. Does "money taken" include coupons and gift cards? Order 3 was paid only by coupon. I suggest excluding coupons; finance should decide on gift cards.
3. Are amounts in cents (1000 = $10.00)? And should returned orders count as money taken? Order 1 is returned but still shows a 1000 payment, and I see no refund field.
4. Can a returned order be the customer's first order? I suggest yes. Does raw_orders hold full history? If not, "first" only means first in this table.
5. Who fills sales_channel, and can past orders be backfilled? If not, launch with region only.

Checks before writing SQL
- sales_channel: count nulls, empty strings and each value, by month. Expect only web, store, phone.
- Regions: customers with several rows, with none, or with two rows on the same date (these need a tie-break rule).
- order_date: newest value. Samples show only January 2018, so confirm the table is still loading. raw_payments has no date, so its freshness must be confirmed with its owner.
- Payments: orders with no payment (show 0 or blank?), payments with no matching order, negative amounts, list of payment methods.
- raw_orders.id and raw_customers.id are unique; every user_id finds a customer.
- After joining: still 99 rows, and total amount_paid equals the payments total under the agreed rules.

Next step: answer the questions and run the checks, starting with sales_channel. Then the SQL can be written.
