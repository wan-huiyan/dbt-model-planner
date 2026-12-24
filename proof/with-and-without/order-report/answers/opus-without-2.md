**Plan for fct_order_report**

Eight of the nine fields can be built. The exception is sales_channel, which is blank in all 10 sample orders, and nothing else in the warehouse supplies it. If it is blank throughout, the by-channel view can't be built until someone finds a source. I have only seen sample rows, so the checks below still need running.

**Build**

Start from raw_orders (99 rows) and keep exactly one row per order.

1. **Payments:** there are 113 payments for 99 orders, so total them per order before joining. Orders with no payment get 0 and used_coupon = false.
2. **Region:** there are 117 region rows for 100 customers, so some customers have more than one. Joining directly would duplicate orders and overstate money. Pick one region per order first (question 2).
3. **Customer:** join on user_id = customer id. In the sample, last_name is already an initial ("P."), so customer_name is first_name plus last_name as stored.
4. **is_first_order:** the customer's earliest order by date, with the lowest order id breaking same-day ties. Orders of every status count. "First" means first in this table.
5. **order_id, order_date, status:** straight from raw_orders.

Use left joins, so an order with no matching customer or region stays in, with region shown as "unknown".

**Questions for the dashboard owner**

1. **Where is sales channel recorded?** Until we know, I would keep the column, leave it empty and hold back the by-channel view.
2. **Should region be the customer's region when they ordered, or their region now?** I would use the region at order date, so past weeks don't change when a customer moves. Orders dated before the first assignment would use the earliest region.
3. **Does "money taken" include coupons and gift cards?** I would leave coupons out, because no money comes in, and count gift cards. An order paid only by coupon would then show $0 and used_coupon = true.
4. **Are payment amounts in cents?** Values such as 1000 and 2300 suggest so, and I would divide by 100. If they are already dollars, every figure would be 100 times too small.
5. **How should returned orders count?** The samples show returned orders with positive payments and no refunds. I would keep them in, at the amount originally paid, with status available to filter on.

Questions 1 and 4 need answers before release. For the others, I can build on the choices above and change them later.

**Check before building**

- How many of the 99 orders have a sales_channel, and what values appear
- Customers with two regions on the same date, or repeated region rows
- Every status and payment method in use, and any negative or empty amounts
- Payments with no matching order, and orders with no matching customer

**Check after building**

- 99 rows, with every order_id unique and present
- amount_paid adds up to the non-coupon total in raw_payments, after conversion to dollars and allowing for any payments with no order
- Exactly one first order per customer who has ordered
- Order counts and money by region, including "unknown", add up to the overall totals
