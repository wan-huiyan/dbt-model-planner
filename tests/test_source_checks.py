"""source_checks.py against synthetic DuckDB data with known faults."""
import contextlib
import csv
import datetime as dt
import io
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "plugins/dbt-model-planner/scripts"))
sys.path.insert(0, str(ROOT / "examples"))

import duckdb  # noqa: E402

import make_demo_db  # noqa: E402
import source_checks  # noqa: E402

TODAY = "2026-12-23"


class SourceChecks(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.db = str(Path(self.dir.name) / "demo.duckdb")
        make_demo_db.build(self.db)

    def write(self, name, rows):
        path = Path(self.dir.name) / name
        with open(path, "w", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=sorted({k for r in rows for k in r}))
            writer.writeheader()
            writer.writerows(rows)
        return str(path)

    def run_checks(self, sheet, joins=None, today=TODAY):
        args = ["--sheet", sheet, "--duckdb", self.db, "--today", today]
        if joins:
            args += ["--joins", joins]
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = source_checks.main(args)
        return code, out.getvalue()

    def field(self, table, column, **extra):
        row = {"Target Column": column, "Source Table": table, "Source Field": column,
               "Freshness Column": "none"}
        row.update(extra)
        return row

    def one(self, table, column, **extra):
        return self.run_checks(self.write("s.csv", [self.field(table, column, **extra)]))

    def join(self, left, right, key, once="no"):
        sheet = self.write("s.csv", [self.field("analytics.orders", "revenue")])
        joins = self.write("j.csv", [{"Left Table": left, "Right Table": right, "Left Key": key,
                                      "Right Key": key, "One Left Row Per Key": once}])
        return self.run_checks(sheet, joins)

    def test_clean_control_passes(self):
        code, out = self.one("analytics.orders", "revenue",
                             **{"Freshness Column": "order_date", "Max Age Days": "2", "Min Filled %": "99"})
        self.assertEqual(code, 0, out)

    def test_missing_column(self):
        code, out = self.one("analytics.orders", "gift_message")
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"FAIL\s+exists")

    def test_missing_table(self):
        self.assertEqual(self.one("analytics.nothing", "revenue")[0], 1)

    def test_column_that_is_all_null(self):
        code, out = self.one("analytics.orders", "discount_code")
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"FAIL\s+filled\s+0 of 200")

    def test_min_filled(self):
        self.assertEqual(self.one("analytics.orders", "revenue", **{"Min Filled %": "100"})[0], 0)
        duckdb.connect(self.db).execute("UPDATE analytics.orders SET revenue = NULL WHERE order_id <= 100").close()
        self.assertEqual(self.one("analytics.orders", "revenue", **{"Min Filled %": "99"})[0], 1)

    def test_filled_since_catches_a_column_that_stopped(self):
        duckdb.connect(self.db).execute(
            "UPDATE analytics.orders SET channel = NULL WHERE order_date >= DATE '2026-12-16'").close()
        extra = {"Freshness Column": "order_date", "Max Age Days": "2"}
        self.assertEqual(self.one("analytics.orders", "channel", **extra)[0], 0)
        code, out = self.one("analytics.orders", "channel", **extra, **{"Filled Since": "2026-12-16"})
        self.assertEqual(code, 1, out)

    def test_stale_table(self):
        code, out = self.one("analytics.customers", "segment",
                             **{"Freshness Column": "updated_at", "Max Age Days": "7"})
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"FAIL\s+fresh\s+newest 2026-10-01, 83 days old")

    def test_empty_table_is_not_fresh_or_filled(self):
        duckdb.connect(self.db).execute("DELETE FROM analytics.customers").close()
        code, out = self.one("analytics.customers", "segment",
                             **{"Freshness Column": "updated_at", "Max Age Days": "7"})
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"FAIL\s+filled")
        self.assertRegex(out, r"FAIL\s+fresh")

    def test_a_date_in_the_future_is_not_fresh(self):
        duckdb.connect(self.db).execute(
            "UPDATE analytics.customers SET updated_at = DATE '9999-12-31' WHERE customer_id = 1").close()
        code, out = self.one("analytics.customers", "segment",
                             **{"Freshness Column": "updated_at", "Max Age Days": "7"})
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"FAIL\s+fresh\s+newest 9999-12-31 is in the future")

    def test_a_day_ahead_is_allowed_for_time_zones(self):
        extra = {"Freshness Column": "order_date", "Max Age Days": "2"}
        self.assertEqual(self.run_checks(self.write("s.csv", [self.field("analytics.orders", "revenue", **extra)]),
                                         today="2026-12-21")[0], 0)

    def test_no_freshness_rule_is_not_a_pass(self):
        self.assertEqual(self.one("analytics.orders", "revenue", **{"Freshness Column": ""})[0], 2)

    def test_bad_names_cannot_be_checked(self):
        self.assertEqual(self.one("analytics.orders", "revenue; DROP TABLE x")[0], 2)
        self.assertEqual(self.one("", "revenue")[0], 2)

    def test_a_function_name_is_not_taken_for_a_column(self):
        self.assertEqual(self.one("analytics.orders", "current_date")[0], 1)

    def test_empty_sheet_and_missing_database_are_not_passes(self):
        path = Path(self.dir.name) / "empty.csv"
        path.write_text("Target Column,Source Table,Source Field\n")
        self.assertEqual(self.run_checks(str(path))[0], 2)
        self.db = str(Path(self.dir.name) / "absent.duckdb")
        self.assertEqual(self.one("analytics.orders", "revenue")[0], 2)

    def test_out_of_scope_rows_are_skipped_but_cannot_make_a_pass(self):
        code, _ = self.one("analytics.orders", "gift_message", Status="OUT OF SCOPE")
        self.assertEqual(code, 2)

    def test_duplicate_join_key(self):
        code, out = self.join("analytics.orders", "analytics.products", "product_id")
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"FAIL\s+fanout\s+200 rows before, 240 after")

    def test_clean_join(self):
        self.assertEqual(self.join("analytics.orders", "analytics.customers", "customer_id")[0], 0)

    def test_a_join_that_matches_nothing_is_not_clean(self):
        con = duckdb.connect(self.db)
        con.execute("CREATE TABLE analytics.no_rows AS SELECT * FROM analytics.products WHERE false").close()
        code, out = self.join("analytics.orders", "analytics.no_rows", "product_id", once="yes")
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"FAIL\s+fanout\s+0 of 200 left rows find a match")
        self.assertNotRegex(out, r"PASS\s+repeat")

    def test_an_empty_joins_file_is_not_a_pass(self):
        joins = Path(self.dir.name) / "j.csv"
        joins.write_text("Left Table,Right Table,Left Key,Right Key\n")
        sheet = self.write("s.csv", [self.field("analytics.orders", "revenue")])
        self.assertEqual(self.run_checks(sheet, str(joins))[0], 2)

    def test_an_unquoted_comma_is_reported_not_a_crash(self):
        path = Path(self.dir.name) / "s.csv"
        path.write_text("Source Table,Source Field,Freshness Column\nanalytics.orders,revenue,none,and more\n")
        code, out = self.run_checks(str(path))
        self.assertEqual(code, 2, out)
        self.assertIn("line 2: more cells than the header", out)

    def test_values_repeat_although_row_count_does_not_change(self):
        code, out = self.join("analytics.events", "analytics.orders", "order_id", once="yes")
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"PASS\s+fanout\s+150 rows before, 150 after")
        self.assertRegex(out, r"FAIL\s+repeat\s+50 matched key\(s\) sit on 150 left rows")

    def test_example_files_give_exactly_the_planted_faults(self):
        code, out = self.run_checks(str(ROOT / "examples/signoff.csv"), str(ROOT / "examples/joins.csv"))
        self.assertEqual(code, 1)
        self.assertEqual(sum(line.strip().startswith("FAIL") for line in out.splitlines()), 5, out)
        self.assertNotIn("CANNOT", out)

    def test_print_sql_runs_as_written(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = source_checks.main(["--sheet", str(ROOT / "examples/signoff.csv"),
                                       "--joins", str(ROOT / "examples/joins.csv"), "--print-sql"])
        self.assertEqual(code, 0)
        con = duckdb.connect(self.db, read_only=True)
        self.addCleanup(con.close)
        statements = [s for s in out.getvalue().split(";") if "SELECT" in s]
        for statement in statements:
            if "gift_message" not in statement:
                con.execute(statement)
        self.assertGreater(len(statements), 20)


if __name__ == "__main__":
    unittest.main()
