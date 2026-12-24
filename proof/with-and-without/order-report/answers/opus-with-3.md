**The model can't be signed off yet. `sales_channel` may have no data, and four definitions need your decision.** I only saw row counts and the first 10 rows of each table, so the checks below still need running on the full tables.

**Grain:** one row per order, starting from `raw_orders`. The result must have exactly 99 rows.

| Field | Source and logic | State |
|---|---|---|
| order_id, order_date | `raw_orders.id`, `order_date` | Ready |
| status | `raw_orders.status` | Ready; list all values |
| sales_channel | `raw_orders.sales_channel` | **Blocked:** blank in all 10 sample rows |
| customer_name | `first_name`, space, `last_name`, joined on `user_id = raw_customers.id` | Ready; `last_name` already holds an initial ("P.") |
| region | `raw_customer_regions`, cut to one row per order | Decision 1 |
| amount_paid | Sum of `raw_payments.amount` per order, divided by 100 if it is in cents | Decisions 2 and 3 |
| used_coupon | True if any payment on the order is `coupon`; false if none | Ready |
| is_first_order | Customer's earliest order by `order_date`, then `id`, over all orders | Decision 4 |

**Two joins would duplicate orders**
- **Payments:** 113 rows for 99 orders, and order 9 has two. Sum to one row per order before joining.
- **Regions:** 117 rows for 100 customers, so some customers have several. Pick one row before joining, or their orders and money are counted more than once.

Use left joins so that no order is dropped. Show a missing region as "unknown" and an order without payments as 0.

**Decisions for you**
1. **Region:** the customer's region on the order date, or their latest? I suggest the order date, so past weeks don't change when a customer moves.
2. **Units:** is `amount` in cents? Values such as 1000 and 2300 suggest so, but nothing confirms it.
3. **Money taken:** do coupon and gift card payments count? Order 4 has only a 2500 coupon payment in the sample. I suggest excluding coupons; finance should decide on gift cards. Should returned orders count as zero? I see no refund data.
4. **First order:** does a returned order count as the first? I suggest yes. If orders before 2018 are missing, some "first" orders will be wrong.

**Checks before any SQL is written**
1. Count `sales_channel` by value, including nulls and empty strings. If it is empty, the by-channel view can't be built: no other table holds channel. Ask the owner of the order system for a source, or drop the view from this release.
2. Find customers with several regions, two regions on the same `assigned_on`, no region, or a first assignment after their order.
3. Confirm `id` is unique in orders and customers, and that every `user_id` and payment `order_id` finds a match.
4. Check the newest `order_date`. The samples are from January 2018, and a weekly dashboard needs current data.
5. Look for negative or null payment amounts.

**After the build:** confirm 99 rows, unique `order_id`, and total `amount_paid` equal to the total of the included payments.

Payments have no date, so the dashboard can only show money by the week the order was placed.

**Next step:** run check 1 and answer the four decisions.
