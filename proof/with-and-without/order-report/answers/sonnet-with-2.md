Plan: one row per order from raw_orders (99 rows), with everything else joined so that count never changes. Settle these first.

Decisions and blockers
1. sales_channel is blank in all 10 sample orders, and no other table has it. Count filled values across all 99 rows. If it is mostly empty, the channel view can't be built until the source is fixed.
2. Region: 117 rows for 100 customers, so some have several (customers 3 and 8 do). Region when ordered, or current region? Customer 3's order on 2018-01-02 is south under the first, east under the second. I suggest region when ordered, so past weeks don't shift; "unknown" if none applies.
3. What is "money taken"? Do coupons count (order 4 is 2500, coupon only)? Gift cards? Returned orders (order 1 was returned but has a payment, and I see no refund data)? I suggest excluding coupons and confirming the other two with finance.
4. Amounts are integers that look like cents. Confirm before dividing by 100.

Field mapping (proposed, not signed off)
- order_id: raw_orders.id
- order_date, status, sales_channel: same names in raw_orders
- customer_name: first_name, space, last_name (already an initial, "P."); join user_id to raw_customers.id
- region: raw_customer_regions on customer_id, latest assigned_on on or before order_date; check for same-day ties
- amount_paid: raw_payments.amount, filtered per decision 3, summed by order_id before joining (113 payments, 99 orders; order 9 has two). Zero or blank when there is no payment?
- used_coupon: any payment for the order with method "coupon" and amount above zero
- is_first_order: earliest order_date per user_id, ties broken by lowest id. Should returned orders count? This means first in this table, which is only "first ever" if the history is complete.

Checks before and after building (none run yet; I only had sample rows)
- Order, customer and payment ids are unique.
- Every order finds its customer, and every payment finds its order.
- Every column's filled rate, including blank text.
- All status and payment method values.
- Output has 99 rows and 99 distinct order_ids.
- Total amount_paid reconciles to raw_payments after agreed exclusions.
- Latest order_date. The sample rows are from January 2018; if nothing is recent, a weekly dashboard will show nothing current. Payments and customers show no date to check freshness with.

Also confirm that the dashboard's weeks are based on order date (payments have no date), and which day a week starts.
