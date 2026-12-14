-- QA test-case and defect tracker schema (SQLite / standard SQL)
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
