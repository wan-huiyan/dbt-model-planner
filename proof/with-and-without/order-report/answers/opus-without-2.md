The model can be built, except that sales_channel may have no data. It is blank in all 10 sample orders, and no other table holds it. Count the filled rows in raw_orders first. If the column is empty, the by-channel view needs a new source. Until then I'd show "unknown" rather than guess.

PLAN

Start from raw_orders and left join everything else, so the result stays at 99 rows, one per order.

- order_id, order_date, status: straight from raw_orders.
- customer_name: first_name, a space, then last_name. last_name already holds just an initial ("P."), so don't shorten it or add a full stop.
- amount_paid: add up raw_payments per order before joining. There are 113 payments for 99 orders, and order 9 has two, so a direct join would duplicate orders. Orders with no payment get 0.
- used_coupon: true if the order has a coupon payment above 0. Zero-value payments exist (order 9 has a bank transfer of 0).
- region: raw_customer_regions is a history, with 117 rows for 100 customers. Pick one row per order before joining: the latest one assigned on or before the order date. If the customer's first assignment came after the order, use that first one.
- is_first_order: the customer's earliest order by order_date, with the lowest id breaking ties. This means first in this table. The sample orders start in January 2018 but customers have regions from 2017, so earlier orders may be missing.

QUESTIONS FOR YOU

1. Are payment amounts in cents? They are whole numbers such as 1000 and 2300, with no unit given. I'd assume cents and divide by 100. If that's wrong, every total is out by a factor of 100.
2. Do coupons count as money taken? Order 4 was paid with a 2500 coupon. I'd leave coupons out of amount_paid, because no money comes in, and keep used_coupon as the flag. If you want the full order value instead, they go back in. Gift cards raise a similar question; I'd count them.
3. Should returned orders count? Orders 1 and 8 are returned but still show positive payments, and I see no refunds in the sample. I'd keep the rows and amounts, so the dashboard can filter on status. Unfiltered, money taken would include returned orders.
4. Region at the time of the order, or region today? Customer 3 ordered on 2 January 2018 in south and moved to east in March. I'd use the region at the time, so past weeks don't change when a customer moves. Using today's region would move that order to east.

CHECKS

- order_id is unique and never empty, and the row count equals raw_orders.
- Total amount_paid equals the non-coupon total in raw_payments, converted to dollars. Any gap means payments without a matching order.
- Every order finds a customer and a region; list any that don't.
- Each customer with orders has exactly one first order.
- No customer has two regions assigned on the same day.
- List the actual values of status, sales_channel, payment_method and region, since I've only seen 10 rows of each table.
