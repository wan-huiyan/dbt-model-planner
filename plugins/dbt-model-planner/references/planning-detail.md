# Planning detail

Longer guidance for steps 1 to 3.

## Ask the person who will use the model
Ask the user to confirm these with them, before the sheet:

1. What is the grain? One row per what?
2. Which events count as conversions, if any?
3. How will they use the output? An example of their downstream input is worth
   more than a long column list.
4. Will they transform it further, or read it straight into a dashboard or model?

If the grain turns out wrong later (event level, not session level), go back to
step 1. Do not patch the sheet.

## Explore before you map
- `dbt_project.yml`: dialect (via `profile:`), materialisation defaults, schema
  naming, vars. Also `packages.yml`, `.sqlfluff`, `.gitignore`. `profiles.yml` is
  often in `~/.dbt/`, and does not exist in dbt Cloud.
- Project rules: contributor docs, `CLAUDE.md`, the pull request template,
  recently merged pull requests.
- Models already in the target area, staging models and their `.yml`, earlier work
  elsewhere. Cite reusable code with file and line.
- For each source: materialisation, grain, join keys, last update column.

## Handling review feedback

| Feedback | Do |
|---|---|
| "looks good" | the reviewer marks it CONFIRMED |
| "ignore" | mark OUT OF SCOPE |
| "check if X exists" | write a query, keep ACTION NEEDED |
| "use X instead of Y" | change source and logic |
| "not sure" | keep ACTION NEEDED |
| "add a fallback" | add the `coalesce` to the logic |
| a correction to an assumption | check which other rows it changes |
| a change of grain or scope | go back to step 1 |

## Questions that need a query
Coverage (`count(*)`, `count(x)`, `count(distinct x)`), value distribution, filter
impact, join row counts. Keep them in one SQL file, each tied to a sheet row and
marked PENDING or DONE. If the user runs them by hand, combine related ones with
`union all` and a `query_id` column, so there is one download.

## Auditing event names

```sql
select 'action' as field_source, action as event_value,
       count(*) as event_count, count(distinct session_id) as session_count
from events where action is not null group by 1, 2
union all
select 'name', event_name, count(*), count(distinct session_id)
from events where action is null and event_name is not null group by 1, 2
union all
select 'all_null', '(none)', count(*), count(distinct session_id)
from events where action is null and event_name is null group by 1, 2
order by 1, 4 desc
```
