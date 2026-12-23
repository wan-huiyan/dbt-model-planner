# Changelog

## 3.0.0 (2026-12-23)
- The skill is now about sign-off and source checks. It hands SQL writing to
  dbt Labs' agent skills; the earlier building advice is in `references/`.
- New `scripts/source_checks.py`: exists, filled, fresh, join fan-out and repeated
  values, tested on DuckDB with synthetic data. A date in the future is not fresh,
  and a join that matches nothing does not pass.
- Added the MIT licence file.
- Fixed the clone install, which left SKILL.md nested.
- All version fields now agree.

## 2.2.0 (2026-03)
- Fuller trigger description, eval suite and composability notes.

Trigger wording and the eval suite were first improved with
[schliff](https://github.com/Zandereins/schliff).
