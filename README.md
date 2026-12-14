# Service Desk QA Tracker

A QA test-case and defect tracker for an IT service-desk / CRM system,
built as a personal portfolio project in December 2026. All data is
synthetic sample data — no employer or university data is included.

## What it demonstrates
- **Functional test design** — 12 test cases mapped to 6 requirements,
  including negative cases (missing fields, negative hours, invalid
  status transitions), in `test_cases.csv`
- **Test planning** — scope, entry/exit criteria, defect workflow, and
  regression/smoke strategy in `TEST_PLAN.md`, modeled on an
  Azure DevOps-style workflow (backlog item -> test plan -> test case ->
  defect -> retest)
- **SQL** — schema design plus reporting queries (pass rate, open defects
  by severity, requirement traceability, coverage check) in `schema.sql`
  and `queries.sql`
- **Python** — `qa_tracker.py` builds the database, loads sample execution
  results and defects, and prints a QA execution report
- **Automated tests** — unit tests in `test_qa_tracker.py`

## Run it
```bash
python3 qa_tracker.py          # print the QA execution report
python3 -m unittest -v         # run the unit tests
```

Sample output:
```
QA EXECUTION REPORT
========================================
Test cases: 12
Pass: 9  Fail: 2  Blocked: 1
Pass rate (executed only): 81.8%
...
```

## Background
Built to connect my FSU ITS Salesforce internship experience (sandbox
configuration and testing, Service Desk support) and my Kyra Solutions
software internship (Java timesheet application, code reviews) to formal
QA practice: test plans, traceability, defect severity/status tracking,
and SQL-based reporting.

## Next steps
- Add a defect-aging report (days open by severity)
- Port the report generator to C# to practice the .NET stack
- Add test-run history so pass rate can be trended across builds
