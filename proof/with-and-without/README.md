# With and without the skill

| Test | Model | With the skill | Without | Out of |
|---|---|---|---|---|
| [order-report](order-report/) | Sonnet 5.6 | 14.0 | 13.0 | 14 |
| [order-report](order-report/) | Opus 5.6 | 14.0 | 13.7 | 14 |

Each score is the average of three runs, each marked by two markers. With three runs a side, a gap under a point can be chance.

## How it was run

- 24 December 2026, in Claude Code subagents that do not load the author's own settings.
- Both sides got the same task and files. The only difference: one side was first told to read `SKILL.md`, the sign-off template, `planning-detail.md` and `source_checks.py` as of commit `8e0b1f4`, as "a guide for this kind of work, use what helps".
- The scoring sheet was written before any run. It was written by an agent that had read the skill, so it may favour what the skill looks for.
- Two Opus 5.6 agents marked the answers without being told which side wrote them. They got the answers in opposite orders.
- Every run is published here, whichever way it went. An earlier round on a smaller model is left out, because it is no longer the kind of model people use for this.
- The base data is the first 10 rows of the three seed files in [jaffle_shop_duckdb](https://github.com/dbt-labs/jaffle_shop_duckdb) (Apache-2.0, commit `20cc904`). We added an empty column and a table that multiplies orders when joined.
- Neither side had a warehouse to query, so this tests the written plan, not the script.

## What is in each folder

- `task/`: what both sides were given
- `scoring-sheet.md`: the sheet the markers used
- `answers/`: all answers, named by model, side and run
- `marks.csv`: every score from both markers
