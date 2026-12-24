The model can be built as one row per order, but the sales channel split may not be possible, and three definitions need your decision. I have seen only the first 10 rows of each table.

**Possible blocker**

`sales_channel` is blank in all 10 sample orders, and no other table holds it. If it is blank throughout, the dashboard cannot split by channel until the source is fixed. I would show blanks as "unknown", not guess. Who owns that data?

**Questions for you**

1. **Which region counts when a customer has moved?** There are 117 region rows for 100 customers. Customer 3 was in south, then moved to east on 2018-03-22, after placing order 2 in January. I suggest the region on the order date (south), so past weeks don't change when someone moves. Using the current region would move that order to east.
2. **Is a coupon "money taken"?** Orders 3 and 4 were paid wholly by coupon. I would include coupons, because the spec describes them as a way of paying. Leaving them out would cut the 10 sample payments from 14,100 to 11,500. Gift cards raise the same question.
3. **Do returned orders count?** Orders 1 and 8 are returned but still show full payments, and I see no refund records. I would keep every order and its original payment, with `status` available for filtering. The money total would then be before refunds.

**Please confirm:** payment amounts look like cents (whole numbers such as 1000 and 2300), so I would divide by 100. If they are already dollars, that would make every total 100 times too small.

**Build plan**

1. Start from `raw_orders`, which sets the row count at 99.
2. Add up `raw_payments` to one row per order before joining. There are 113 payments, so a direct join would repeat orders. Orders with no payment get 0.
3. Set `used_coupon` to true if the order has a coupon payment above zero. Zero-value payments do exist (payment 10).
4. Pick one region per order: the latest one assigned on or before the order date. If the order is earlier than any assignment, use the customer's first region. If there is none, use "unknown".
5. Join customers on `user_id`. In the sample, `last_name` is already an initial ("P."), so `customer_name` is just the two columns joined, giving "Michael P.". If full surnames appear further down, shorten them.
6. Set `is_first_order` on each customer's earliest order date, with the lowest order id breaking ties. Returned orders count.

**Checks before release**

- 99 rows, with `order_id` unique and never empty.
- Total `amount_paid` equals total `raw_payments` divided by 100, and no payment lacks a matching order.
- Each customer with orders has exactly one first order.
- Every order matches a customer, and no customer has two regions assigned on the same day.
- List all values of `status`, `payment_method`, `region` and `sales_channel`, with a count of blanks.

I would run the `sales_channel` count first, since it decides whether half the dashboard can work.
