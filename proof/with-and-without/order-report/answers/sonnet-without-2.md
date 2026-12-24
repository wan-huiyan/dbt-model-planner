Check this first: sales_channel is blank in all 10 sample orders, and no other table holds it. Please count how many of the 99 orders have a value, and which values appear. If it is mostly empty, the dashboard cannot report by channel until it is fixed at source. I would not guess it from payment method or default it to "web". The rest of the model can still be built.

Build plan (one row per order)

1. Start from raw_orders and keep all 99 rows. Take order_id, order_date, status and sales_channel, showing blank channels as "unknown".

2. customer_name: join on user_id = customers.id and combine first_name and last_name. The last name is already an initial with a period.

3. region: raw_customer_regions has 117 rows for 100 customers, apparently because some have more than one assignment. A direct join could duplicate orders and inflate totals. Pick one per order: the latest assigned_on on or before order_date, so a later move does not rewrite past weeks. If there is none, use "unknown". Check for two assignments on the same day.

4. Payments: summarise to one row per order before joining, since there are 113 payments for 99 orders.
- amount_paid: sum of non-coupon payments, divided by 100. The values look like cents, but please confirm against one known order.
- used_coupon: true if any payment method is coupon.
- Orders with no payment get 0 and false.

5. is_first_order: rank each customer's orders by order_date, then id. For now, returned orders count. The sample orders start in January 2018 while region assignments go back to 2017, so there may be earlier orders missing. If so, this means "first order in this data".

Checks to run
- Exactly 99 rows, with order_id unique and not null.
- Total amount_paid equals the non-coupon total in raw_payments, in dollars.
- Every order matches a customer.
- List the distinct status and channel values, and count unknown regions.

Questions for you (my defaults are above or here)
- Is a coupon money taken? I assume not, so a coupon-only order (orders 3 and 4) shows $0. Gift card payments I count as money.
- Returned orders 1 and 8 still have payments, and I see no refund records. I would keep the amount as recorded and have the dashboard filter or separate returns by status. As it stands, "money taken" is not net of refunds.
- Should region be the one at the time of the order (my default) or the customer's current one?
- Should a returned order count as a customer's first order?
