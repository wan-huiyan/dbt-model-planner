The model is straightforward to build, but sales_channel may make half the dashboard impossible.

Resolve first

1. sales_channel is empty in all 10 sample orders, and no other table has it. I can't tell whether the other 89 are empty too. Count values across raw_orders first. If it is empty, ask where channel is recorded. Don't default or infer it.

2. Region has history: 117 rows for 100 customers, so a direct join can duplicate orders and double-count money. I propose the region in effect on the order date, so past weeks don't move. It matters: order 2 (customer 3, 2 January 2018) is south then, but east now.

3. "Money taken" needs a definition. My default is all payments, including coupons and gift cards, and including returned orders, with status available for filtering. Orders 1 and 8 are returned but have payments, and I see no refund data.

Build

- Staging: one model per raw table, renaming keys (orders.user_id is the customer id). Convert amount to dollars. The values look like cents (1000, 2500), but confirm against a known order.
- Payments: aggregate to one row per order (113 payments, 99 orders; order 9 has two). Produce amount_paid and used_coupon (any coupon amount above zero).
- Regions: turn assignments into date ranges, each ending where the next begins.
- Final fct_order_report: start from orders and left join customers, payments and the region range. Unpaid orders get 0 and false. Orders with no matching region stay, labelled "unknown".
- customer_name: first_name, a space, last_name (already an initial).
- is_first_order: earliest order_date per customer, lowest order id breaking ties, returned orders included. This assumes raw_orders holds the full history.

Tests

- order_id unique and not null; row count equals raw_orders.
- Total amount_paid equals total raw payments converted to dollars; no payments without an order.
- One region per customer per assigned_on date.
- Every order has a customer; count those with unknown region.
- sales_channel is web, store or phone; review the actual status values.
- Exactly one first order per ordering customer.

Questions for the owner, with my defaults

- Where does channel come from, if the column is empty? No safe default; the channel view waits.
- Region at order date or today's? Order date.
- Do coupons, gift cards and returned orders count as money taken? Yes, all, until told otherwise.
- Do returned orders count in order counts and as a first order? Yes.
