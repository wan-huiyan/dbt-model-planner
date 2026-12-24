The model is straightforward apart from sales channel, which may block half of the dashboard's purpose.

Settle these first:

1. Sales channel. It is empty in all 10 sampled orders, and I see no other source for it. First count the filled values across all 99 orders. If there are none, someone needs to say where channel comes from. I would not default it to "web" or infer it from payment method. The regional view can proceed meanwhile.

2. Region. There are 117 region rows for 100 customers, so joining them directly would duplicate orders and inflate counts and money. Customer 3 was south, then east from 22 March 2018, and has an order on 2 January 2018. I propose the region in force on the order date (south here), so past sales don't move when a customer is reassigned. If you want current region, say so. An order with no applicable assignment stays, marked "unknown".

3. Money taken. Should coupon payments count? What about returned orders, which can still carry payments (order 1 does)? My default is to exclude coupons from amount_paid and keep the payment amount on returned orders, leaving the dashboard to filter by status. I see no refund data. Gift cards would count, unless you record that money when the card is sold.

4. Units. Amounts such as 1000 and 2500 look like cents, so I would divide by 100. Please confirm.

Build:

- Stage the four raw tables with clear column names.
- Reduce payments to one row per order (113 payments, 99 orders; order 9 has two). Calculate the amount and whether any coupon payment above zero exists.
- Pick one region per order, with a fixed tie-break if two assignments share a date.
- Start from orders and left join payments, customer and region. Orders without payments get 0 and used_coupon false.
- customer_name is first_name, a space, then last_name, which is already an initial with a period.
- is_first_order marks each customer's earliest order by date, then order id. All statuses count, assuming the order table holds full history.

Checks:

- Row count equals raw orders (99), with order_id unique and not null.
- Total amount_paid reconciles to raw payments after the unit and coupon rules.
- Each customer with orders has exactly one first order.
- Every order's customer exists.
- Report the number of unknown regions and blank channels.
- List the status, channel and payment method values found, then add accepted-value tests.
