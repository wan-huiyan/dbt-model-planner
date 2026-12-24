# dbt Model Planner

[![license](https://img.shields.io/github/license/wan-huiyan/dbt-model-planner)](LICENSE) [![Claude Code](https://img.shields.io/badge/Claude_Code-skill-orange)](https://claude.com/claude-code)

For an analytics engineer handed a dashboard spec. It gets field-by-field sign-off
on where every number comes from, and checks each source **exists**, is **filled**
and is **fresh**, and that no join fans out, **before** SQL is written.

For writing the SQL, use dbt Labs' own
[agent skills](https://github.com/dbt-labs/dbt-agent-skills). This skill hands
them a signed-off mapping.

## The check

A sheet and three joins over **synthetic** data with five planted faults
(`examples/`), run on DuckDB:

```text
discount_code <- analytics.orders.discount_code
  PASS         exists
  FAIL         filled  0 of 200 rows (0.0%)
gift_message <- analytics.orders.gift_message
  FAIL         exists  Binder Error: Table "src" does not have a column named "gift_message"
customer_segment <- analytics.customers.segment
  FAIL         fresh   newest 2026-10-01, 83 days old, limit 7
analytics.orders LEFT JOIN analytics.products ON product_id
  FAIL         fanout  200 rows before, 240 after
analytics.events LEFT JOIN analytics.orders ON order_id
  PASS         fanout  150 rows before, 150 after
  FAIL         repeat  50 matched key(s) sit on 150 left rows: right-hand values repeat
```

The last one is the quiet one: the row count does not change, but every order's
revenue would be counted three times. All five faults are reported and the clean
columns and join pass. Full output: [examples/demo-output.txt](examples/demo-output.txt).

```bash
pip install duckdb
python3 examples/make_demo_db.py demo.duckdb
python3 plugins/dbt-model-planner/scripts/source_checks.py \
  --sheet examples/signoff.csv --joins examples/joins.csv --duckdb demo.duckdb --today 2026-12-23
```

The script runs the checks on **DuckDB only**. For Snowflake, BigQuery,
Databricks or Postgres it prints the queries (`--print-sql`) for you to run; that
path is not tested on those warehouses. The demo shows that the checks catch these
faults.

## With and without the skill

We gave one dashboard spec, with an empty column and a join that multiplies orders, to agents with and without
this skill. Three runs each, marked blind, out of 14:

| Model | With the skill | Without |
|---|---|---|
| Sonnet 5.6 | 13.7 | 13.7 |
| Opus 5.6 | 14.0 | 13.7 |

**A tie.** Both sides found the empty column and the customers with several regions every time. Asked for a plan, a current
model writes a good one without this skill. What the skill adds is the sign-off sheet and the script that checks the
real tables. Neither was part of the score. [Task, answers and scores](proof/with-and-without/).

## The sign-off sheet

One row per target field and source column:
[template](plugins/dbt-model-planner/references/signoff-template.csv),
[filled example](examples/signoff.csv). `Review Feedback` is left blank for the
person who signs it off.

## Install

```bash
/plugin marketplace add wan-huiyan/dbt-model-planner
/plugin install dbt-model-planner@wan-huiyan-dbt-model-planner
```

Or copy the skill folder:

```bash
git clone --depth 1 https://github.com/wan-huiyan/dbt-model-planner.git /tmp/dbt-model-planner
mkdir -p ~/.claude/skills && cp -R /tmp/dbt-model-planner/plugins/dbt-model-planner ~/.claude/skills/dbt-model-planner
```

For Cursor, copy the same folder to `~/.cursor/skills/dbt-model-planner`.

## Use

Ask Claude, for example:

- "I have a target schema for a new dbt model. Map it to our source tables."
- "Which source tables should I use for this report?"
- "Create a planning spreadsheet for this model."
- "Validate the source fields before I write SQL."

History: [CHANGELOG.md](CHANGELOG.md). Licence: [MIT](LICENSE).
