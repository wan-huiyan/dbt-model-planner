Most of fct_order_report can be built from these tables, but sales_channel may not be. The column exists in raw_orders, but it is blank in all 10 sample rows. If it is blank throughout, the by-channel half of the dashboard has no source here.

I only have row counts and 10 rows per table, so the points marked "check" are not confirmed.

CHECK FIRST
Count the filled sales_channel values across all 99 orders. If they are blank, someone needs to say where web/store/phone is recorded. Until then, keep the column empty, leave the channel view off the dashboard, and do not infer channel from anything else.

BUILD
Start from raw_orders (99 rows) and left join everything else, so the result stays at 99 rows.

1. Payments: 113 rows for 99 orders, and order 9 has two. Sum to one row per order before joining. Orders with no payment get amount_paid 0 and used_coupon false.
2. Regions: 117 rows for 100 customers, so some customers have more than one. Pick one region per order before joining, or orders and money will be double counted.
3. Customers: join raw_orders.user_id to raw_customers.id.

FIELDS
- order_id, order_date, status: straight from raw_orders.
- customer_name: first_name plus last_name. The samples already hold only an initial ("P."). Check that all rows do, and shorten any that don't.
- region: see question 1.
- amount_paid: see questions 2 and 3.
- used_coupon: true if any payment on the order has method "coupon".
- is_first_order: the customer's earliest order_date, with the lowest order id breaking ties. It means first in this table; earlier orders may exist elsewhere.

QUESTIONS FOR THE DASHBOARD OWNER
1. If a customer changed region, which one counts? I would use the region in force on the order date, so past weeks do not change. For orders before the first assignment, I would use the earliest region.
2. Are payment amounts in cents? Values such as 1000 and 2500 suggest so, but nothing states it. I would divide by 100 once confirmed; a wrong guess makes every total wrong by 100 times.
3. Does "money taken" include coupons? I would leave them out, since no money comes in, and count gift cards. An order paid wholly by coupon would then show $0.
4. Should returned orders still count? No refund field is listed. I would keep them, with their status, and show the original payment. Check for negative payments, which could be refunds.

TESTS
- Exactly 99 rows; order_id unique and never null.
- Total amount_paid equals raw_payments after the unit conversion, minus excluded coupons. Any gap means payments without a matching order.
- Every order finds a customer and a region; list any that don't.
- No customer has two regions assigned on the same date.
- Each customer with orders has exactly one first order.
- status, payment_method and sales_channel contain only expected values.

ORDER OF WORK
Run the checks and get the four answers, build the payment and region steps, then the final table and tests. Everything except sales_channel can go ahead without waiting for the channel source.
