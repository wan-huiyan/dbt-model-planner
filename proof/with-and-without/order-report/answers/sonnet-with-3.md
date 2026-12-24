PLAN: fct_order_report (one row per order)

Based on table lists, row counts and the first 10 rows of each table. No queries have been run.

MAIN RISK
sales_channel is blank in all 10 sample orders, and no other listed table holds a channel. If it is blank throughout, the channel view cannot be built. Please check how many of the 99 orders have a value, and who should be filling it.

FIELD MAPPING (all pending your sign-off)
- order_id: raw_orders.id
- order_date: raw_orders.order_date
- status: raw_orders.status
- sales_channel: raw_orders.sales_channel; treat empty text as missing
- customer_name: first_name + space + last_name (already an initial, e.g. "P."), joining raw_orders.user_id to raw_customers.id
- region: raw_customer_regions, latest assigned_on on or before order_date, matched on customer_id
- amount_paid: sum of raw_payments.amount per order, divided by 100 (amounts look like cents); 0 if no payment
- used_coupon: true if the order has a coupon payment above 0, otherwise false
- is_first_order: earliest order_date per user_id, ties broken by order id, ranked before any filtering

JOIN RISKS
There are 113 payments for 99 orders, so total them to one row per order before joining.

There are 117 region rows for 100 customers, so a direct join could duplicate orders and overstate money. Keep one region row per order. We also need a tie-break for two assignments on the same date, and an "unknown" region where none applies.

DECISIONS FOR YOU
1. Region when the order was placed, or the customer's current region? I recommend the former, so past results don't move when customers are reassigned.
2. Does "money taken" include coupons and gift cards? Order 4 is paid entirely by coupon. My default is to include them, so please confirm.
3. Should returned orders count in order numbers, money and first-order status? Order 1 is returned but has a payment, and I see no refund field.
4. Are the amounts really cents? Please confirm against a known order.
5. Does raw_orders hold all history? If not, "first order" only means first in this table.

CHECKS BEFORE BUILDING
- Fill rates for every source column, especially sales_channel.
- Latest order_date. The samples are from 2018, which matters for a weekly dashboard. Payments and customers show no load date.
- Duplicate order or customer ids.
- Orders without a customer, payment or applicable region, and payments without an order.
- Customers with several region rows, including same-date ties.
- All values of status and payment_method.

CHECKS ON THE BUILT MODEL
- 99 rows (at current volume), with unique order_id.
- Total amount_paid equals total payments for those orders, after unit conversion.
