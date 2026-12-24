# Tables

## raw_customers (100 rows)

| column | type |
|---|---|
| id | integer |
| first_name | text |
| last_name | text |

## raw_orders (99 rows)

| column | type |
|---|---|
| id | integer |
| user_id | integer |
| order_date | date |
| status | text |
| sales_channel | text |

## raw_payments (113 rows)

| column | type |
|---|---|
| id | integer |
| order_id | integer |
| payment_method | text |
| amount | integer |

## raw_customer_regions (117 rows)

| column | type |
|---|---|
| customer_id | integer |
| region | text |
| assigned_on | date |
