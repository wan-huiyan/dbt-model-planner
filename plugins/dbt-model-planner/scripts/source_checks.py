#!/usr/bin/env python3
"""Check the sources named in a sign-off sheet before anyone writes SQL.

For every row of the sheet:
  exists   the source column is in the table
  filled   it holds values, at or above "Min Filled %" (an empty string counts as a value)
  fresh    the newest "Freshness Column" value is within "Max Age Days"
For every row of the joins file:
  fanout   a LEFT JOIN finds at least one match and does not add rows
  repeat   if "One Left Row Per Key" is yes, no right-hand row lands on two left rows

    python3 source_checks.py --sheet signoff.csv --joins joins.csv --duckdb warehouse.duckdb
    python3 source_checks.py --sheet signoff.csv --joins joins.csv --print-sql

--print-sql writes the queries for you to run in another warehouse. Only DuckDB is
run and tested by this script.

Exit codes: 0 every check passed, 1 a check failed, 2 something could not be
checked. Exit 2 is never a pass. Needs `pip install duckdb` for --duckdb.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import re
import sys

TABLE = re.compile(r"^`?[A-Za-z_][A-Za-z0-9_\-]*(\.[A-Za-z_][A-Za-z0-9_\-]*){0,2}`?$")
COLUMN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
EXTRA_CELLS = "extra cells"
PASS, FAIL, CANNOT, WAIVED = "PASS", "FAIL", "CANNOT CHECK", "WAIVED"


class BadRow(Exception):
    pass


def name(value: str, pattern: re.Pattern, what: str) -> str:
    value = (value or "").strip()
    if not pattern.match(value):
        raise BadRow(f"{what} is missing or not a plain name: {value!r}")
    return value


def date_literal(value: str) -> str:
    try:
        return dt.date.fromisoformat(value.strip()).isoformat()
    except ValueError:
        raise BadRow(f'"Filled Since" is not a YYYY-MM-DD date: {value!r}')


# ---------- the queries ----------

def exists_sql(table: str, column: str) -> str:
    # The column is qualified, so a warehouse cannot read it as a function name.
    return f"SELECT src.{column} FROM {table} AS src LIMIT 0"


def filled_sql(table: str, column: str, since_column: str = "", since: str = "") -> str:
    where = f" WHERE src.{since_column} >= DATE '{since}'" if since else ""
    return f"SELECT COUNT(*) AS total_rows, COUNT(src.{column}) AS filled_rows FROM {table} AS src{where}"


def fresh_sql(table: str, column: str) -> str:
    return f"SELECT MAX(src.{column}) AS latest FROM {table} AS src"


def join_on(left_keys: list[str], right_keys: list[str]) -> str:
    return " AND ".join(f"l.{a} = r.{b}" for a, b in zip(left_keys, right_keys))


def fanout_sql(left: str, right: str, lk: list[str], rk: list[str]) -> str:
    return (f"SELECT (SELECT COUNT(*) FROM {left} AS l) AS rows_before, "
            f"(SELECT COUNT(*) FROM {left} AS l LEFT JOIN {right} AS r ON {join_on(lk, rk)}) AS rows_after, "
            f"(SELECT COUNT(*) FROM {left} AS l WHERE EXISTS "
            f"(SELECT 1 FROM {right} AS r WHERE {join_on(lk, rk)})) AS rows_matched")


def repeat_sql(left: str, right: str, lk: list[str], rk: list[str]) -> str:
    keys = ", ".join(f"l.{k}" for k in lk)
    return (f"SELECT COUNT(*) AS keys_on_several_rows, COALESCE(SUM(n), 0) AS rows_involved FROM ("
            f"SELECT {keys}, COUNT(*) AS n FROM {left} AS l "
            f"WHERE EXISTS (SELECT 1 FROM {right} AS r WHERE {join_on(lk, rk)}) "
            f"GROUP BY {keys} HAVING COUNT(*) > 1) AS d")


# ---------- reading the sheet and the joins ----------

def read_csv(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        rows = []
        for row in csv.DictReader(fh):
            extra = row.pop(None, None)
            clean = {(k or "").strip(): (v or "").strip() for k, v in row.items()}
            if extra:  # an unquoted comma has moved every later cell
                clean[EXTRA_CELLS] = str(len(extra))
            rows.append(clean)
        return rows


def field_checks(row: dict) -> dict:
    """Turn one sheet row into its queries and limits."""
    table = name(row.get("Source Table"), TABLE, '"Source Table"')
    column = name(row.get("Source Field"), COLUMN, '"Source Field"')
    fresh_column = row.get("Freshness Column", "")
    waived = fresh_column.lower() == "none"
    since = row.get("Filled Since", "")
    check = {
        "label": f"{row.get('Target Column') or column} <- {table}.{column}",
        "exists": exists_sql(table, column),
        "min_filled": row.get("Min Filled %", ""),
        "max_age": row.get("Max Age Days", ""),
        "waived": waived,
        "fresh": None,
    }
    if fresh_column and not waived:
        fresh_column = name(fresh_column, COLUMN, '"Freshness Column"')
        check["fresh"] = fresh_sql(table, fresh_column)
    if since:
        if not check["fresh"]:
            raise BadRow('"Filled Since" needs a "Freshness Column" to filter on')
        check["filled"] = filled_sql(table, column, fresh_column, date_literal(since))
    else:
        check["filled"] = filled_sql(table, column)
    return check


def join_checks(row: dict) -> dict:
    left = name(row.get("Left Table"), TABLE, '"Left Table"')
    right = name(row.get("Right Table"), TABLE, '"Right Table"')
    lk = [name(k, COLUMN, '"Left Key"') for k in row.get("Left Key", "").split("+")]
    rk = [name(k, COLUMN, '"Right Key"') for k in row.get("Right Key", "").split("+")]
    if len(lk) != len(rk):
        raise BadRow("Left Key and Right Key need the same number of columns")
    return {
        "label": f"{left} LEFT JOIN {right} ON {'+'.join(lk)}",
        "fanout": fanout_sql(left, right, lk, rk),
        "repeat": repeat_sql(left, right, lk, rk)
        if row.get("One Left Row Per Key", "").lower() in ("yes", "y", "true") else None,
    }


# ---------- running on DuckDB ----------

def run_field(con, check: dict, today: dt.date) -> list[tuple[str, str, str]]:
    import duckdb

    try:
        con.execute(check["exists"])
    except (duckdb.BinderException, duckdb.CatalogException) as exc:
        return [("exists", FAIL, str(exc).splitlines()[0])]
    except duckdb.Error as exc:
        return [("exists", CANNOT, str(exc).splitlines()[0])]
    out = [("exists", PASS, "")]

    try:
        total, filled = con.execute(check["filled"]).fetchone()
        need = float(check["min_filled"]) if check["min_filled"] else None
        if not total:
            out.append(("filled", FAIL, "the table has no rows to measure"))
        else:
            pct = 100.0 * filled / total
            ok = filled > 0 and (need is None or pct >= need)
            detail = f"{filled} of {total} rows ({pct:.1f}%)" + (f", needs {need:g}%" if need is not None else "")
            out.append(("filled", PASS if ok else FAIL, detail))
    except (duckdb.Error, ValueError) as exc:
        out.append(("filled", CANNOT, str(exc).splitlines()[0]))

    if check["waived"]:
        out.append(("fresh", WAIVED, "sheet says none"))
    elif not check["fresh"] or not check["max_age"]:
        out.append(("fresh", CANNOT, 'set "Freshness Column" and "Max Age Days", or write none'))
    else:
        try:
            latest = con.execute(check["fresh"]).fetchone()[0]
            if latest is None:
                out.append(("fresh", FAIL, "no newest value: the table or column is empty"))
            else:
                day = latest.date() if isinstance(latest, dt.datetime) else (
                    latest if isinstance(latest, dt.date) else dt.date.fromisoformat(str(latest)[:10]))
                age, limit = (today - day).days, int(check["max_age"])
                if age < -1:  # one day of slack for time zones
                    out.append(("fresh", FAIL, f"newest {day} is in the future: placeholder or bad dates"))
                else:
                    out.append(("fresh", PASS if age <= limit else FAIL,
                                f"newest {day}, {age} days old, limit {limit}"))
        except (duckdb.Error, ValueError) as exc:
            out.append(("fresh", CANNOT, str(exc).splitlines()[0]))
    return out


def run_join(con, check: dict) -> list[tuple[str, str, str]]:
    import duckdb

    out = []
    try:
        before, after, matched = con.execute(check["fanout"]).fetchone()
        if not before:
            return [("fanout", CANNOT, "the left table has no rows")]
        if not matched:
            return [("fanout", FAIL, f"0 of {before} left rows find a match: wrong key, or the right table is empty")]
        out.append(("fanout", PASS if after == before else FAIL, f"{before} rows before, {after} after"))
        if check["repeat"]:
            keys, rows = con.execute(check["repeat"]).fetchone()
            out.append(("repeat", PASS if not keys else FAIL,
                        "each matched key is on one left row" if not keys
                        else f"{keys} matched key(s) sit on {rows} left rows: right-hand values repeat"))
    except duckdb.Error as exc:
        out.append(("fanout", CANNOT, str(exc).splitlines()[0]))
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--sheet", required=True, help="the sign-off sheet (CSV)")
    p.add_argument("--joins", help="the joins to test (CSV)")
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--duckdb", help="DuckDB database file to check, opened read-only")
    mode.add_argument("--print-sql", action="store_true", help="print the queries and check nothing")
    p.add_argument("--today", type=dt.date.fromisoformat, default=dt.datetime.now(dt.timezone.utc).date())
    args = p.parse_args(argv)

    try:
        sheet = read_csv(args.sheet)
        joins = read_csv(args.joins) if args.joins else []
    except (OSError, csv.Error, UnicodeError) as exc:
        print(f"{CANNOT}  {exc}", file=sys.stderr)
        return 2
    if args.joins and not joins:
        print(f"{CANNOT}  the joins file has no rows", file=sys.stderr)
        return 2
    if not sheet:
        print(f"{CANNOT}  the sheet has no rows", file=sys.stderr)
        return 2

    con = None
    if args.duckdb:
        try:
            import duckdb

            con = duckdb.connect(args.duckdb, read_only=True)
        except Exception as exc:  # no driver, no file, or locked
            print(f"{CANNOT}  {exc}", file=sys.stderr)
            return 2

    seen: set[str] = set()
    todo = [(row, field_checks, i) for i, row in enumerate(sheet, start=2)]
    todo += [(row, join_checks, i) for i, row in enumerate(joins, start=2)]
    for row, build, line in todo:
        # A field the reviewer dropped from scope is not checked.
        if build is field_checks and row.get("Status", "").upper() == "OUT OF SCOPE":
            continue
        try:
            if row.get(EXTRA_CELLS):
                raise BadRow("more cells than the header. Put quotes around any cell with a comma in it")
            check = build(row)
        except BadRow as exc:
            seen.add(CANNOT)
            print(f"{CANNOT:<13}line {line}: {exc}")
            continue
        if args.print_sql:
            print(f"-- {check['label']}")
            for key in ("exists", "filled", "fresh", "fanout", "repeat"):
                if check.get(key):
                    print(f"-- {key}\n{check[key]};")
            print()
            continue
        results = run_field(con, check, args.today) if build is field_checks else run_join(con, check)
        print(check["label"])
        for kind, verdict, detail in results:
            seen.add(verdict)
            print(f"  {verdict:<13}{kind:<8}{detail}".rstrip())

    if args.print_sql:
        return 2 if CANNOT in seen else 0
    if PASS not in seen and FAIL not in seen:
        seen.add(CANNOT)
    code = 1 if FAIL in seen else 2 if CANNOT in seen else 0
    print({0: "RESULT: every check passed", 1: "RESULT: at least one check failed",
           2: "RESULT: some checks could not run. Do not treat this as a pass"}[code])
    return code


if __name__ == "__main__":
    sys.exit(main())
