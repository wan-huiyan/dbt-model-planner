Plan for fct_order_report: one row per order, starting from raw_orders.

SORT OUT FIRST
1. sales_channel is blank in all 10 sample orders, and no other table has it. The dashboard splits by channel, so count the filled values across all 99 orders. If it is mostly empty, we need another source.
2. raw_customer_regions has 117 rows for 100 customers, so some have several. A plain join would repeat orders and inflate counts and money. I suggest the latest region assigned on or before the order date, so past sales don't move when a customer is reassigned. The alternative is today's region for all history.

FIELD MAPPING (proposed, not yet confirmed)
order_id: raw_orders.id
order_date: raw_orders.order_date
status: raw_orders.status
sales_channel: raw_orders.sales_channel (at risk, see above)
customer_name: raw_customers.first_name, a space, then last_name (already an initial), joined on raw_orders.user_id = raw_customers.id
region: raw_customer_regions.region, matched on customer_id and reduced to one row per order. Decide how to break same-day ties, and show "unknown" if nothing matches.
amount_paid: sum of raw_payments.amount per order_id, divided by 100 (the values look like cents)
used_coupon: true if any payment for the order has payment_method = coupon
is_first_order: earliest order_date per user_id, ties broken by lowest id

Summarise payments to one row per order before joining; order 9 already has two payments. Keep orders with no payment (amount 0, coupon false).

QUESTIONS FOR YOU
1. Does "money taken" include coupons and gift cards? A coupon may not be money received.
2. Should returned orders keep their amount, show zero, or be excluded from sales totals? I see no refunds in the sample.
3. Are amounts really in cents?
4. Can a returned order count as a customer's first order?
5. Which region rule do you want? If an order predates every assignment, should it be "unknown" or take the earliest region?

CHECKS BEFORE AND AFTER BUILDING
- raw_orders.id and raw_customers.id are unique, and every order finds its customer.
- Every payment belongs to an order.
- The result still has 99 rows and 99 distinct order IDs.
- Total payments are the same before and after the joins.
- Count orders with no region or no payment.
- Check the latest dates. The sample orders are from January 2018, and I see no load timestamp, so confirm the tables are still being updated before this feeds a weekly dashboard.

I only had the table list, row counts and first ten rows of each table, so none of these checks has been run on the full data.
