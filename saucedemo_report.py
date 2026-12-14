"""SQL reporting for the SauceDemo manual test run.

Loads saucedemo_test_cases.csv (executed cases with Pass/Fail results) and
saucedemo_defects.csv (defects logged from failures) into SQLite and reports
pass rate plus defects by severity and module — the same reporting pattern
as qa_tracker.py, applied to a real public practice website
(https://www.saucedemo.com, Sauce Labs' QA demo store).
"""
import csv
import os
import sqlite3

HERE = os.path.dirname(os.path.abspath(__file__))


def load_db(cases_path=None, defects_path=None):
    cases_path = cases_path or os.path.join(HERE, "saucedemo_test_cases.csv")
    defects_path = defects_path or os.path.join(HERE, "saucedemo_defects.csv")
    conn = sqlite3.connect(":memory:")
    conn.execute(
        "CREATE TABLE sd_test_cases (id TEXT, module TEXT, account TEXT, "
        "title TEXT, expected TEXT, actual TEXT, result TEXT)"
    )
    conn.execute(
        "CREATE TABLE sd_defects (id TEXT, test_case_id TEXT, module TEXT, "
        "account TEXT, title TEXT, severity TEXT, status TEXT, "
        "steps TEXT, expected TEXT, actual TEXT)"
    )
    with open(cases_path, newline="", encoding="utf-8") as f:
        conn.executemany(
            "INSERT INTO sd_test_cases VALUES (:id,:module,:account,:title,:expected,:actual,:result)",
            list(csv.DictReader(f)),
        )
    with open(defects_path, newline="", encoding="utf-8") as f:
        conn.executemany(
            "INSERT INTO sd_defects VALUES (:id,:test_case_id,:module,:account,:title,:severity,:status,:steps,:expected,:actual)",
            list(csv.DictReader(f)),
        )
    conn.commit()
    return conn


def pass_rate(conn):
    passed, executed = conn.execute(
        "SELECT SUM(result='Pass'), SUM(result IN ('Pass','Fail')) FROM sd_test_cases"
    ).fetchone()
    return round(100.0 * passed / executed, 1) if executed else 0.0


def defects_by_severity(conn):
    return conn.execute(
        """SELECT severity, COUNT(*) FROM sd_defects GROUP BY severity
           ORDER BY CASE severity WHEN 'Critical' THEN 1 WHEN 'High' THEN 2
                                  WHEN 'Medium' THEN 3 ELSE 4 END"""
    ).fetchall()


def defects_by_module(conn):
    return conn.execute(
        "SELECT module, COUNT(*) FROM sd_defects GROUP BY module ORDER BY COUNT(*) DESC"
    ).fetchall()


def results_by_module(conn):
    return conn.execute(
        """SELECT module,
                  SUM(result='Pass') AS passed,
                  SUM(result='Fail') AS failed
           FROM sd_test_cases GROUP BY module ORDER BY module"""
    ).fetchall()


def report(conn):
    lines = ["SAUCEDEMO TEST RUN REPORT", "=" * 40]
    total = conn.execute("SELECT COUNT(*) FROM sd_test_cases").fetchone()[0]
    counts = dict(conn.execute(
        "SELECT result, COUNT(*) FROM sd_test_cases GROUP BY result").fetchall())
    lines.append(f"Test cases executed: {total}")
    lines.append(f"Pass: {counts.get('Pass',0)}  Fail: {counts.get('Fail',0)}")
    lines.append(f"Pass rate: {pass_rate(conn)}%")
    lines.append("")
    lines.append("Results by module (pass/fail):")
    for module, passed, failed in results_by_module(conn):
        lines.append(f"  {module}: {passed}/{failed}")
    lines.append("")
    lines.append("Defects by severity:")
    for severity, n in defects_by_severity(conn):
        lines.append(f"  {severity}: {n}")
    lines.append("")
    lines.append("Defects by module:")
    for module, n in defects_by_module(conn):
        lines.append(f"  {module}: {n}")
    lines.append("")
    lines.append("Defect list:")
    for did, sev, title in conn.execute(
            "SELECT id, severity, title FROM sd_defects ORDER BY id"):
        lines.append(f"  {did} [{sev}] {title}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(report(load_db()))
