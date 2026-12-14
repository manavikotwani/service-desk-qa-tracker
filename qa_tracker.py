"""QA test-case and defect tracker for an IT service-desk / CRM system.

Personal portfolio project (Dec 2026). All data is synthetic sample data —
no employer or university data is included.

Demonstrates: functional test-case management, defect logging and aging,
requirement-to-test-case traceability, and SQL reporting (SQLite).
"""
import sqlite3

SCHEMA = """
CREATE TABLE test_cases (
    id INTEGER PRIMARY KEY,
    requirement_id TEXT NOT NULL,
    title TEXT NOT NULL,
    steps TEXT NOT NULL,
    expected_result TEXT NOT NULL,
    priority TEXT CHECK (priority IN ('High','Medium','Low')) NOT NULL
);
CREATE TABLE test_runs (
    id INTEGER PRIMARY KEY,
    test_case_id INTEGER NOT NULL REFERENCES test_cases(id),
    environment TEXT NOT NULL,
    result TEXT CHECK (result IN ('Pass','Fail','Blocked')) NOT NULL,
    run_date TEXT NOT NULL,
    tester TEXT NOT NULL
);
CREATE TABLE defects (
    id INTEGER PRIMARY KEY,
    test_case_id INTEGER REFERENCES test_cases(id),
    title TEXT NOT NULL,
    severity TEXT CHECK (severity IN ('Critical','High','Medium','Low')) NOT NULL,
    status TEXT CHECK (status IN ('New','In Progress','Fixed','Retest','Closed')) NOT NULL,
    opened_date TEXT NOT NULL,
    closed_date TEXT
);
"""

SAMPLE_TEST_CASES = [
    ("REQ-001", "Chatbot answers a password-reset question", "Open chatbot; ask 'How do I reset my password?'", "Bot returns the approved reset steps and a help-desk link", "High"),
    ("REQ-001", "Chatbot escalates an unknown question", "Ask a question outside the knowledge base", "Bot offers to create a support ticket instead of guessing", "High"),
    ("REQ-002", "Create a support ticket with all required fields", "Submit ticket with name, email, category, description", "Ticket is created with a confirmation number", "High"),
    ("REQ-002", "Reject a ticket missing a required field", "Submit ticket with blank email", "Validation error names the missing field; no ticket created", "Medium"),
    ("REQ-003", "Agent assigns a ticket", "Open unassigned ticket; assign to an agent", "Ticket status changes to In Progress and owner is saved", "High"),
    ("REQ-003", "Ticket status transitions in order", "Move ticket New -> In Progress -> Resolved -> Closed", "Each transition is allowed; skipping Resolved is blocked", "Medium"),
    ("REQ-004", "Search tickets by keyword", "Search 'password' in ticket list", "Only tickets containing the keyword are returned", "Medium"),
    ("REQ-004", "Filter tickets by status and priority", "Filter Status=New, Priority=High", "Only new high-priority tickets are returned", "Medium"),
    ("REQ-005", "Timesheet entry totals hours correctly", "Enter 8h Mon-Fri; save", "Weekly total shows 40 hours", "High"),
    ("REQ-005", "Reject negative timesheet hours", "Enter -2 hours; save", "Validation error; entry is not saved", "High"),
    ("REQ-006", "Report counts open tickets by category", "Open the category report", "Counts match a manual count of open tickets per category", "Low"),
    ("REQ-006", "Export report to CSV", "Export the category report", "CSV downloads with headers and one row per category", "Low"),
]

SAMPLE_RUNS = [
    (1, "QA", "Pass", "2026-12-14", "M. Kotwani"),
    (2, "QA", "Pass", "2026-12-14", "M. Kotwani"),
    (3, "QA", "Pass", "2026-12-14", "M. Kotwani"),
    (4, "QA", "Fail", "2026-12-14", "M. Kotwani"),
    (5, "QA", "Pass", "2026-12-14", "M. Kotwani"),
    (6, "QA", "Fail", "2026-12-14", "M. Kotwani"),
    (7, "QA", "Pass", "2026-12-14", "M. Kotwani"),
    (8, "QA", "Blocked", "2026-12-14", "M. Kotwani"),
    (9, "QA", "Pass", "2026-12-14", "M. Kotwani"),
    (10, "QA", "Pass", "2026-12-14", "M. Kotwani"),
    (11, "QA", "Pass", "2026-12-14", "M. Kotwani"),
    (12, "QA", "Pass", "2026-12-14", "M. Kotwani"),
]

SAMPLE_DEFECTS = [
    (4, "Blank-email ticket shows generic error instead of naming the field", "Medium", "New", "2026-12-14", None),
    (6, "Ticket can skip Resolved and go straight to Closed", "High", "In Progress", "2026-12-14", None),
    (8, "Status+priority filter returns no rows in QA environment", "Medium", "New", "2026-12-14", None),
]


def build_db(path=":memory:"):
    """Create the database and load synthetic sample data."""
    conn = sqlite3.connect(path)
    conn.executescript(SCHEMA)
    conn.executemany(
        "INSERT INTO test_cases (requirement_id, title, steps, expected_result, priority) VALUES (?,?,?,?,?)",
        SAMPLE_TEST_CASES,
    )
    conn.executemany(
        "INSERT INTO test_runs (test_case_id, environment, result, run_date, tester) VALUES (?,?,?,?,?)",
        SAMPLE_RUNS,
    )
    conn.executemany(
        "INSERT INTO defects (test_case_id, title, severity, status, opened_date, closed_date) VALUES (?,?,?,?,?,?)",
        SAMPLE_DEFECTS,
    )
    conn.commit()
    return conn


def pass_rate(conn):
    """Percentage of executed (Pass/Fail) runs that passed. Blocked is excluded."""
    passed, executed = conn.execute(
        "SELECT SUM(result='Pass'), SUM(result IN ('Pass','Fail')) FROM test_runs"
    ).fetchone()
    return round(100.0 * passed / executed, 1) if executed else 0.0


def open_defects_by_severity(conn):
    return conn.execute(
        """SELECT severity, COUNT(*) FROM defects
           WHERE status != 'Closed'
           GROUP BY severity
           ORDER BY CASE severity WHEN 'Critical' THEN 1 WHEN 'High' THEN 2
                                  WHEN 'Medium' THEN 3 ELSE 4 END"""
    ).fetchall()


def traceability(conn):
    """Requirement -> test cases -> latest result, for coverage review."""
    return conn.execute(
        """SELECT tc.requirement_id, tc.id, tc.title, tr.result
           FROM test_cases tc
           LEFT JOIN test_runs tr ON tr.test_case_id = tc.id
           ORDER BY tc.requirement_id, tc.id"""
    ).fetchall()


def report(conn):
    lines = ["QA EXECUTION REPORT", "=" * 40]
    total = conn.execute("SELECT COUNT(*) FROM test_cases").fetchone()[0]
    counts = dict(conn.execute("SELECT result, COUNT(*) FROM test_runs GROUP BY result").fetchall())
    lines.append(f"Test cases: {total}")
    lines.append(f"Pass: {counts.get('Pass',0)}  Fail: {counts.get('Fail',0)}  Blocked: {counts.get('Blocked',0)}")
    lines.append(f"Pass rate (executed only): {pass_rate(conn)}%")
    lines.append("")
    lines.append("Open defects by severity:")
    for severity, n in open_defects_by_severity(conn):
        lines.append(f"  {severity}: {n}")
    lines.append("")
    lines.append("Traceability (requirement -> test case -> result):")
    for req, tc_id, title, result in traceability(conn):
        lines.append(f"  {req}  TC-{tc_id:02d}  [{result or 'Not run'}]  {title}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(report(build_db()))
