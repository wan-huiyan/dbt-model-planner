The model can be built from these four tables, but sales_channel may have no data, and two definitions need your decision first. I have seen only the first 10 rows of each table.

QUESTIONS FOR YOU

1. Is sales_channel ever filled in? It is blank in all 10 sample orders. If it is blank throughout, the by-channel view cannot be built from these tables, and we need another source. If only older orders are blank, I would show them as "unknown". I would not guess a channel.

2. Which region counts when a customer has moved? There are 117 region rows for 100 customers. Customer 3, for example, ordered on 2 January 2018 while in south, then moved to east on 22 March. I would use the region on the order date, so past weeks do not change when someone moves. Using today's region would restate history.

3. What counts as "money taken"? Payments include coupons and gift cards, and some orders are returned. My default is to add up every payment, coupons included, and leave returned orders in with their status showing. If coupons are discounts, they should come out. No refunds are visible in the samples, so returned orders would still count as money taken.

PLAN

Start from raw_orders and keep one row per order. Reduce every other table to at most one row per order before joining.

- Payments: total by order_id first, because an order can have several (order 9 has two). Amounts look like cents (1000, 2500), so divide by 100. Please confirm the unit. Orders with no payment get 0.
- used_coupon: true if any payment on the order is a coupon above zero, otherwise false.
- Region: take the customer's latest assignment on or before the order date. If the order predates their first assignment, or they have none, show "unknown". If two assignments share a date, there is no reliable way to choose, so flag it.
- customer_name: join user_id to raw_customers.id. last_name already holds an initial with a full stop ("P."), so join the two names as they are.
- is_first_order: the customer's earliest order_date, with the lowest order id breaking ties. Returned orders count as orders.
- order_id, order_date and status: straight from raw_orders.

CHECKS BEFORE BUILDING

- Count blank sales_channel values by month.
- List all status and payment_method values.
- Look for payments with no matching order, orders with no matching customer, and duplicate region dates.
- Count orders that predate the customer's first region.

TESTS ON THE FINISHED MODEL

- order_id is unique and never blank, and the row count equals raw_orders (99 now).
- Total amount_paid equals total raw payments divided by 100, apart from any payments with no matching order.
- Each customer with orders has exactly one first order.
- Region is never blank, and the number of "unknown" regions and channels is reported.

The answer to question 1 decides whether the by-channel view is possible. Questions 2 and 3 change the figures but not the structure, so building can start on the defaults.
