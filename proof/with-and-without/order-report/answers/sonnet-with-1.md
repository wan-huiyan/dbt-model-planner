Plan: fct_order_report, one row per order (99 expected), starting from raw_orders and using left joins. I only had table descriptions and first rows, so no data checks have been run and nothing is signed off.

Fields
order_id: raw_orders.id
order_date: raw_orders.order_date
status: raw_orders.status
sales_channel: raw_orders.sales_channel (see 1)
customer_name: first_name + space + last_name from raw_customers, joined on user_id = id. last_name already looks like an initial.
region: raw_customer_regions, joined on customer_id (see 2)
amount_paid: raw_payments.amount, summed per order (see 3)
used_coupon: true if the order has a coupon payment above zero; otherwise false
is_first_order: earliest order_date per user_id, lowest id breaking ties, computed before any filtering

Decisions and risks

1. sales_channel may block the dashboard. It is blank in all 10 sample rows. Count filled values across all 99, by month. If it's mostly blank, who records it? No other listed table has it.

2. Region has history: 117 rows for 100 customers. A plain join would duplicate orders and money. Do you want the region when ordered, or today's? Order 2 (customer 3, 2 January 2018) was south then and is east now. I recommend region when ordered, so past weeks don't move. Show "unknown" if none had been assigned.

3. Money. Sum payments to one row per order before joining (order 9 has two).
- Amounts like 1000 and 2500 look like cents. Please confirm against a known order before I divide by 100.
- Does "money taken" include coupons? I suggest no. Gift cards? I suggest yes.
- Returned orders (such as 1 and 8): there is no refunds table. I suggest keeping the amount paid, with the dashboard filtering on status. Is that right?
- Orders with no payment: I suggest 0.

4. First order. Does a returned order count? I suggest yes. Also, does raw_orders hold all history? Region assignments start in 2017, while the sample orders start in 2018. Missing older orders would make repeat customers look new.

5. Freshness. The sample can't show the latest order date. If data stops in 2018, it can't feed a current weekly dashboard. Payments have no date column, so their freshness can't be checked directly.

Before SQL, run these
- Order and customer ids are unique.
- Every user_id and payment order_id finds its match.
- No customer has two regions assigned on the same date.
- List every status and payment method.
- Find the latest order_date and region assigned_on.

After building, confirm there are still 99 rows and that the order-level money reconciles to raw payments, allowing for any exclusions agreed above.
