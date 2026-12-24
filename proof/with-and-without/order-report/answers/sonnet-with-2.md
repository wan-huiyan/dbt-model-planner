PLAN: fct_order_report (not ready for SQL yet)

Grain: one row per order (99 expected). Start from raw_orders and left join everything else. I saw only table listings and 10 rows per table, so nothing below is verified across the full data.

BIGGEST PROBLEM
sales_channel is blank in all 10 sampled orders, and no other listed table has it. Count filled values across all 99. If it is empty, the dashboard cannot split by channel until someone supplies a source. Do not infer it.

FIELD SOURCES
- order_id: raw_orders.id.
- order_date, status, sales_channel: same-named columns in raw_orders.
- customer_name: raw_customers via user_id = id. first_name + space + last_name (already an initial with a full stop).
- region: raw_customer_regions via user_id = customer_id. There are 117 rows for 100 customers, so reduce to one per order first. Proposed: latest assigned_on on or before order_date.
- amount_paid: raw_payments.amount summed by order_id before joining (113 payments, 99 orders; order 9 has two). Divide by 100 if stored in cents.
- used_coupon: true if any payment for the order has payment_method = coupon, computed in the same summary.
- is_first_order: earliest order_date per user_id, ties broken by lowest order id.

DECISIONS NEEDED
1. Region when the order was placed (recommended: past weeks stay stable), or the customer's current region (history moves when someone is reassigned)?
2. Are amounts in cents? Values such as 1000 and 2300 suggest so.
3. Do coupons and gift cards count as "money taken"? Orders 3 and 4 show coupon payments, so this changes revenue.
4. Returned orders: keep the paid amount, zero it, or exclude it from dashboard totals? No refund table is listed.
5. Can a returned order count as a customer's first?
6. Should an order with no payment show 0 (proposed) or blank?

CHECKS BEFORE SQL
- order id and customer id are unique.
- Every user_id matches a customer, and every payment matches an order.
- No customer has two regions with the same assigned_on.
- Count orders placed before the customer's first region assignment. Decide whether they show "unknown" or the earliest region.
- List all status, sales_channel and payment_method values.
- Check the latest order_date. Sampled orders are from early 2018, which is no use for a weekly dashboard if loading has stopped.
- Confirm order history is complete, otherwise is_first_order will be wrong.

CHECKS AFTER BUILD
- Row count equals raw_orders, with unique order_id.
- Total amount_paid reconciles to raw_payments under the agreed rules.

Next step: run the sales_channel count and get answers to 1-4.
