# IDs read from page URLs

Some event pipelines fill an ID by pattern-matching the URL, for example any path
like `/checkout/{8 digits}`:

```sql
cast(coalesce(order_id_from_payload,
              regexp_extract(page_urlpath, '/checkout/([0-9]{8})', 1)) as bigint) as event_order_id
```

Then **every page view in that flow** carries the order ID, not only the purchase.
A LEFT JOIN to orders on this field copies revenue and other order fields onto all
of those events. The query runs, the row count looks normal, and the sums are
wrong. The same holds for product or category IDs read from URLs.

**Symptom:** order fields on page views. `count(transaction_id)` is far larger than
`count(distinct transaction_id)`.

**Fix.** Pick one conversion event per order, join through it, and gate every
order field on it:

```sql
order_events as (
    select event_id, event_order_id
    from events
    where event_order_id is not null
      and order_placed_in_session = 1          -- true for every event of the session,
    qualify row_number() over (                 -- so still pick one
        partition by session_id, event_order_id
        order by event_time desc, event_id desc
    ) = 1
)

select
    events.*,
    case when order_events.event_id is not null then orders.gross_revenue end as purchase_revenue
from events
left join order_events on events.event_id = order_events.event_id
left join orders on order_events.event_order_id = orders.order_id
```

Then `count(transaction_id)` is about equal to `count(distinct transaction_id)`.
`qualify` is not available in every warehouse; use a subquery there.
