---
name: dbt-model-planner
description: |
  Get field-by-field sign-off on where every number in a new dbt model comes from,
  and check the sources before anyone writes SQL. Use when someone provides a target
  schema, CSV spec, dashboard requirements or reporting brief and asks to build a dbt
  model; needs to map dimensions and metrics to source tables; asks which source
  tables to use; wants to reverse-engineer transformation logic; wants a plan before
  SQL; or mentions "data sources schema", "source mapping", "transformation logic",
  "field mapping" or "document a plan" for a dbt model. Also "help me plan a dbt
  model", "create a planning spreadsheet", "which staging models should I join",
  "validate source fields before writing SQL", "plan a dim/fact model from this brief",
  "map these columns to source tables", "plan the source mappings for this fact table".
  Do NOT use for SQL tuning, data analysis, pipeline orchestration, dbt CI/CD or
  migration, reviewing existing models for bugs, database schema design, dbt unit
  tests, Python cleaning scripts, Looker definitions or churn analysis.
author: Claude Code
version: 3.0.0
date: 2026-12-23
---

# dbt Model Planner

Agree where every field comes from, and prove the sources are usable, **before**
SQL is written. The output is a signed-off sheet and a check result.

For writing the model SQL, tests and YAML, use dbt Labs' own
[agent skills](https://github.com/dbt-labs/dbt-agent-skills)
(`using-dbt-for-analytics-engineering`), and give them the signed-off sheet. If
they are not installed, say so and follow the project's conventions; notes on
those are in [references/building-notes.md](references/building-notes.md).

## Short path or full path

**Short path:** fewer than 8 target fields, sources known, grain confirmed, no
tricky joins. Fill the sheet, run the checks, hand over.

**Full path:** everything else. Do all five steps.

## Step 1: requirements and grain

Read the spec. For each target field note the name, meaning, example values and
relationships ("filled only on order rows"). Decide the **grain** (one row per
what?) and ask if it is not clear. A change of grain later means starting the
mapping again. A very large spec (dozens of source tables, or both detail and
aggregate grains) should be split into several models.

If the spec is empty, ask for it. If you cannot reach the codebase, draft the
sheet anyway and say that exploration and checks happen later.

Ask how the consumer will use the output. More questions, exploration and review
guidance: [references/planning-detail.md](references/planning-detail.md).

Then explore: `dbt_project.yml` (warehouse dialect, for example Databricks or
BigQuery), existing models in the same area, staging models and their `.yml` files,
and earlier work you can reuse. Flag every `incremental` or `microbatch` source: a
column can be in the SQL and missing from the warehouse table.

## Step 2: the sign-off sheet

One row per target field and source column, as CSV (or a spreadsheet with the same
columns). Start from [references/signoff-template.csv](references/signoff-template.csv).

| Column | What goes in it |
|---|---|
| Target Column, Description, Example Values | from the spec |
| Source Model(s) | the dbt model(s) |
| Source Table, Source Field | the production table (`schema.table`) and one column |
| Transformation Logic | how to get from source to target, including the join |
| Reusable From Previous Work | existing code that already does it |
| Questions / Caveats | the exact question, with the options |
| Freshness Column, Max Age Days | the load or event date, and how old is too old. Write `none` to waive |
| Filled Since | optional date: measure "filled" from then on |
| Min Filled % | optional threshold. Blank means at least one value |
| Review Feedback | **leave blank**. It belongs to the reviewer |
| Status | CONFIRMED / ACTION NEEDED / PENDING / OUT OF SCOPE |

Ask for a specific decision ("gross revenue including shipping, or net?"), not
"revenue TBD". List two sources as option A and B with the trade-off.

## Step 3: review

Give the sheet to the person who will sign it off. Read their feedback, update the
rows and show what changed. Repeat until every row is CONFIRMED or OUT OF SCOPE.
Never fill in Review Feedback or mark a row CONFIRMED yourself.

## Step 4: three source checks (exists, filled, fresh)

A column can exist and be all NULL, or be full of old data. All three must pass.
An empty string counts as filled, so look at the values of text columns yourself.

```bash
python3 scripts/source_checks.py --sheet signoff.csv --joins joins.csv --duckdb warehouse.duckdb
python3 scripts/source_checks.py --sheet signoff.csv --joins joins.csv --print-sql
```

The script sits in this skill's folder. It runs the checks itself on DuckDB only.
For another warehouse use `--print-sql`, run the queries there (or through a
database tool) and compare each result with the rules above; say in the sheet
which checks were run by hand. BigQuery and others may need the date filter or
identifiers adjusted.

Exit 0 all passed, 1 something failed, 2 something could not be checked. Exit 2 is
not a pass.

A missing column that the SQL does define usually means an incremental model was
not rebuilt: `dbt run --full-refresh --select <model>` and its parents.

## Step 5: join fan-out

List every join in `joins.csv` (`Left Table, Right Table, Left Key, Right Key,
One Left Row Per Key`; join two key columns with `+`).

- **fanout** fails when a LEFT JOIN returns more rows than the left table, which
  means the right side has duplicate keys. Keep one row per key with
  `row_number()` and a deterministic `order by` (timestamp, then a unique id).
  It also fails when no left row finds a match: the row count is right, but every
  joined column would be NULL.
- **repeat** (when One Left Row Per Key is `yes`) fails when one right-hand row
  lands on several left rows. The row count does not change, but sums do. This is
  what happens with an order ID read from the page URL: every page of the checkout
  carries it, so revenue is counted once per page. See
  [references/url-join-keys.md](references/url-join-keys.md).

## Hand over

Deliver the signed sheet, the check output (with its date), and the open
questions. Then use dbt Labs' skills to write the model. Run step 5 again on the
joins the model actually uses.
