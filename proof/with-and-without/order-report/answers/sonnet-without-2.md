Main risk: sales_channel is blank in all 10 sample orders, and no other table supplies it. I can't tell whether all 99 are blank. Count the filled values first. If there are none, the by-channel view is blocked until someone provides a source. The rest can still be built, with channel left empty rather than guessed.

Build (one row per order)
1. Start from raw_orders (99 rows), keeping order_id, order_date, status and sales_channel.
2. Join raw_customers for customer_name: first_name plus last_name, which is already an initial.
3. Reduce raw_payments (113 rows) to one row per order before joining: total amount, and whether any payment was a coupon. Order 9, for example, has two payments.
4. Pick one region per order from raw_customer_regions (117 rows for 100 customers, so some have several). A plain join would duplicate orders and inflate money.
5. Set is_first_order from the earliest order_date per customer, breaking ties by lowest order id.

Keep every order even if something is missing: no payment means 0 and no coupon; no region shows as "unknown".

Questions that change the dashboard, with my proposed default
- Which region? Default: the one in force on the order date, so past weeks don't move when a customer is reassigned. Customer 3 was south at order 2 (January 2018) and moved east in March. If you want current region, that order counts as east.
- Are amounts in cents? They look like it (integers such as 1000 and 2500). Default: divide by 100. If wrong, money is off a hundredfold.
- Is a coupon "money taken"? Default: exclude coupon amounts from amount_paid but still set used_coupon. Orders 3 and 4 would then show 0 in the sample. Should gift cards be treated the same way? I would include them.
- Do returned orders count? Default: keep them, with their status and recorded payments, and let the dashboard filter. No refunds appear in these tables.
- Do returned orders count as a customer's first order? Default: yes.

Checks before release
- 99 rows, with order_id unique and never empty.
- Total amount_paid reconciles to raw_payments after the coupon and unit rules.
- Count orders with unknown region, including any dated before the customer's first assignment.
- Flag blank or unexpected sales_channel values (expected: web, store, phone).
