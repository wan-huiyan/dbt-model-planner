Plan for fct_order_report

The model can be built, except that the sales channel split may have no data behind it. sales_channel is blank in all 10 order rows I can see. I only have the first rows of each table, so check the full column first. If it is blank throughout, nothing else in these tables can supply it, and the channel half of the dashboard has to wait for the source to be fixed.

Grain: one row per order, starting from raw_orders. Expect exactly 99 rows.

Steps
1. Payments: 113 rows for 99 orders, and order 9 has two. Sum to one row per order before joining, or orders will be duplicated.
2. Regions: 117 rows for 100 customers, with an assigned_on date, so some customers appear more than once. Pick one region per order before joining.
3. Left join customers, regions and payments to orders, so no order is dropped.

Fields
- order_id, order_date, status: straight from raw_orders.
- sales_channel: as recorded. Show blanks as "unknown"; do not guess.
- customer_name: first_name plus last_name. In the sample, last_name is already an initial ("P."). Take the first letter plus a full stop, in case full names appear later.
- region: the latest one assigned on or before the order date. "Unknown" if there is none.
- amount_paid: sum of amount / 100, and 0 if there are no payments. The amounts look like cents (1000, 2300), but no file says so.
- used_coupon: true if any payment on the order has method "coupon", otherwise false.
- is_first_order: true on the customer's earliest order_date, with the lowest order id breaking ties. Work it out over all orders, whatever their status.

Questions for you
1. Is sales_channel filled anywhere, and who owns that source? Until we know, I would build the column but leave the channel charts off.
2. Should region be the one at the time of the order, or the customer's region today? I assumed at the time, so past weeks do not change when a customer moves.
3. Do coupon payments count as money taken? I assumed yes, so amount_paid is the sum of all payment methods. If not, coupon amounts must come out, which lowers the totals.
4. Should returned orders count as money taken? The payments table has no refund column. I assumed the original payment stays, with status available to filter on.
5. Are the amounts in cents?

Checks before building
- Count sales_channel by value, including blanks, and by month.
- List the distinct status and payment_method values.
- Look for customers with two regions on the same date, and orders placed before the customer's first region.
- Look for orders with no payment or no matching customer, and payments with no matching order.

Checks after building
- 99 rows; order_id unique and never null.
- Total amount_paid equals total raw_payments.amount / 100, apart from any payments with no matching order.
- Exactly one first order per customer who has ordered.
- Count of "unknown" regions and channels, reported with the result.
