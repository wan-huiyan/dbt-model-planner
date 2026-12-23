# Notes for building the model

Use dbt Labs' [agent skills](https://github.com/dbt-labs/dbt-agent-skills) for
this. These notes are a fallback and a list of things to check.

## Read the project's rules first
`dbt_project.yml`, `packages.yml`, `.sqlfluff`, contributor docs, the pull request
template and recently merged pull requests. Match naming, CTE style,
materialisation and test conventions. Their rules win over anything here.

## Habits
- `ref()` source CTEs at the top, logic in later CTEs.
- A surrogate key over the grain columns, tested `unique` and `not_null`.
- Group by the grain columns only.
- Do not deduplicate what an upstream model already guarantees.
- Every mapping `case` needs an `else`, or new values silently become NULL.
- `row_number()` needs a tie-breaker: a timestamp alone is not deterministic.

## Dialects

| Pattern | Spark/Databricks | Snowflake | BigQuery | Postgres/Redshift |
|---|---|---|---|---|
| Columns of a table | `DESCRIBE` | `DESCRIBE TABLE` | `INFORMATION_SCHEMA.COLUMNS` | `information_schema` |
| Any value per group | `first()` | `ANY_VALUE()` | `ANY_VALUE()` | `MIN()` |

More in [dialect-patterns.md](dialect-patterns.md).

## Incremental column drift
An `incremental` or `microbatch` model does not get new columns in old tables
unless it is rebuilt, and everything downstream inherits the gap. Confirm with a
schema query and the git history. Fix with `--full-refresh` from the root, or
compute the column from raw fields. `on_schema_change='sync_all_columns'` only
affects runs after it was set.

## Mapping two taxonomies
Put the `case` mapping in the sheet for review, with an `else`.

## Grain mismatch
Target finer than source: join back to the finer table. Target coarser: state the
aggregation in the sheet.

## Event tables
- Several name columns (app, web, native) often hold different kinds of event.
  Count each separately before you `coalesce` them, and keep an
  `event_name_source` column.
- Telemetry (load timings, experiment assignment, heartbeats) can dominate
  volume. Count events by name, propose an exclude list, and have it reviewed
  like the sign-off sheet: every kept and dropped name, with volumes. A dbt seed
  keeps the list editable; make sure `dbt seed` runs before the model.

## Verify before you call it done
Run the model's query on recent data. Check NULL rates, unexpected category
values, row counts before and after each join, freshness, and one entity's
records by eye.
