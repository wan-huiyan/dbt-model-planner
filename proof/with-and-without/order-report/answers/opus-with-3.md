Plan for fct_order_report. It isn't ready to build: sales channel may have no data, and four definitions need your decision. I've only seen the table list and the first 10 rows of each table, so nothing below has been checked on full data.

GRAIN
One row per order, from raw_orders. Expect 99 rows.

BLOCKER
sales_channel is blank in all 10 sample orders. If it is blank throughout, the split by channel can't be built from these tables. Who fills this column, and is the channel recorded elsewhere?

DECISIONS NEEDED
1. Region: some customers have changed region (117 region rows, 100 customers). Order 2 was placed on 2018-01-02 by customer 3, who was in south then and moved to east on 2018-03-22. Should it count as south (region when ordered) or east (current region)? I suggest region when ordered, so past weeks don't change.
2. Coupons: do they count as money taken? Orders 3 and 4 show only coupon payments. I suggest excluding coupons from amount_paid and keeping used_coupon as the flag. Should gift cards count?
3. Returned orders: do they stay in the order counts and money taken? I see no refunds in the samples. I suggest keeping the rows and status, and agreeing the dashboard's rule.
4. Units: is amount in cents? It is a whole number, such as 1000. If so, divide by 100.

FIELD MAPPING
- order_id, order_date, status, sales_channel: directly from raw_orders (order_id is id).
- customer_name: raw_customers, first_name plus last_name. last_name already holds an initial ("P."), so don't shorten it again.
- region: raw_customer_regions, one row per order: the latest assigned_on on or before order_date. Show "unknown" if there is none.
- amount_paid: sum of raw_payments.amount per order, after decisions 2 and 4. Orders with no payment show 0.
- used_coupon: true if the order has a coupon payment above 0, otherwise false.
- is_first_order: true on the customer's earliest order_date, with lowest id breaking ties. It means first in this table, so earlier history would be missed. I assume returned orders count.

JOINS
- Orders to customers: user_id = id.
- Orders to payments: add payments up to one row per order before joining. There are 113 payments for 99 orders, and order 9 has two.
- Orders to regions: pick one region row before joining. A plain join on customer would repeat orders and overstate counts and money.
- Use left joins throughout, so no order is dropped.

CHECKS BEFORE WRITING SQL
1. Count sales_channel values, including nulls and empty strings.
2. List all status and payment_method values.
3. Confirm ids are unique in orders and customers.
4. Count orders with no customer, no payment, or no region on or before the order date, and payments with no order.
5. Look for customers with two regions on the same date.
6. Check the latest order_date. The samples only show January 2018, and a weekly dashboard needs current data.

CHECKS AFTER BUILDING
99 rows, unique order_id, and amount_paid matching the raw payments total under the agreed rules.

NEXT STEP
Please answer the sales channel question and the four decisions, and have someone run the checks. The SQL can then be written.
