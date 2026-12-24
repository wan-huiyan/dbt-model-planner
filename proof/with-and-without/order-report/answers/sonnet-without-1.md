**Check first: sales_channel.** It is blank in all 10 sample orders, and the dashboard splits by it. Count the filled values across all 99. If it's empty, the channel view is blocked until someone names a source. Don't default it to "web" or guess it from payment method.

**Build** (one row per order)

1. **Orders** are the base. Keep all of them.
2. **Payments:** 113 rows for 99 orders (order 9 has two), so total them to one row per order before joining.
   - amount_paid: the sum, divided by 100. The integers (1000, 2300) look like cents, but please confirm.
   - used_coupon: true if any payment with a positive amount has method `coupon`.
   - Orders with no payment get 0 and false.
3. **is_first_order:** rank each user_id's orders by order_date, then order id, before any filtering.
4. **Customer:** left join on user_id = customers.id. customer_name is first_name, a space, then last_name, which already reads like "P.".
5. **Region:** 117 rows for 100 customers, so some must have several rows or belong to unknown IDs. A plain join could duplicate orders and inflate money. Pick one row per order: the latest assigned_on on or before order_date. If there is none, show "unknown". Check for two regions on the same date and ask which wins.

**Checks**

- 99 rows, with unique, non-null order_id.
- Total amount_paid equals the raw payment total after conversion.
- Every payment and order matches a parent record.
- Exactly one first order per ordering customer.
- Count blank channels, unknown regions and unpaid orders.
- List the distinct status, channel and payment method values.

**Questions for you** (with my default)

1. **Where does channel come from, if the column is empty?** This blocks the channel view only.
2. **Region when the order was placed, or the customer's region today?** I'd use the former, so past weeks don't move when someone is reassigned. The latter restates history under current territories.
3. **Do returned orders count in order counts and money?** The tables shown have no refund records. I'd keep every order with its status and have the dashboard exclude returns from money taken. Other unfinished statuses need the same ruling.
4. **Are coupons and gift cards "money taken"?** I'd include them, to match the raw payment total. If you mean cash received, they should come out.
5. **Does a returned order count as a customer's first?** I'd say yes.

One limit: "first order" means first in this table. If older orders were never loaded, some repeat customers will look new. I've only seen the first rows of each table, so the checks above need to run on the full data.
