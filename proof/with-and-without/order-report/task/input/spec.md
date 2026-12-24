# New model: fct_order_report

For the weekly sales dashboard, which shows order counts and money taken, by region and by sales channel.

One row per order.

| field | meaning |
|---|---|
| order_id | the order |
| order_date | day the order was placed |
| status | where the order stands |
| sales_channel | how the order came in: web, store or phone |
| customer_name | first name and last initial |
| region | the customer's sales region |
| amount_paid | money taken for the order, in dollars |
| used_coupon | true if any of it was paid by coupon |
| is_first_order | true on the customer's first order |
