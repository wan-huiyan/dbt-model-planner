PLAN: fct_order_report, one row per order

SETTLE FIRST: SALES CHANNEL
sales_channel is blank in all 10 sample orders. I can't see the other 89. Please count the filled values across raw_orders and ask its owner when and how it is populated. Until then the dashboard can't be trusted by channel. I would carry blanks as "unknown" and not guess from payment method.

BUILD
1. Orders: start from raw_orders (99 rows), which gives order_id, order_date, status and sales_channel.
2. Customers: join on user_id = id (assumed link). customer_name is first_name plus last_name, which already looks like an initial ("P.").
3. Payments: roll up to one row per order before joining, because there are 113 payments and order 9 has two. amount_paid is the sum; used_coupon is true if any coupon payment has an amount above zero. Keep orders with no payment, as 0 and false.
4. Region: raw_customer_regions has 117 rows for 100 customers, so a direct join could duplicate orders and inflate money. Pick one region per order: the latest assigned_on on or before order_date. If none, show "unknown". Check for two regions assigned on the same day.
5. is_first_order: earliest order_date per customer, lowest order id breaking ties.

DECISIONS FOR YOU (my default in each)
- Region: at the time of the order (default, past weeks stay put) or the customer's current region (history moves when someone is reassigned)?
- Units: amounts such as 1000 and 2300 look like cents. I would divide by 100. Please confirm.
- Coupons: is coupon value "money taken"? I would exclude it from amount_paid and still flag used_coupon. Gift cards I would include.
- Returns: order 1 is returned but has a payment, and I see no refunds table. I would keep returned orders as rows with amount_paid showing what was originally paid, so the dashboard must filter or label them. If money should be net of returns, they should be 0.
- Order counts: should returned or unfinished orders count? I would keep all and let the dashboard filter on status.
- First order: does a returned order count? I would say yes. "First" also means first in this table; if history was trimmed, some flags will be wrong.

CHECKS BEFORE RELEASE
- Exactly 99 rows, order_id unique and not null.
- Every order matches a customer; every payment matches an order.
- Total amount_paid reconciles to raw_payments after unit conversion and agreed exclusions.
- List the status and payment_method values in the full tables.
- Count orders with unknown region or channel.

Only the channel question needs an answer before the dashboard is useful. The rest can be built on the defaults and changed.
