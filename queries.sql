-- Reporting queries used by qa_tracker.py

-- 1) Pass rate over executed runs (Blocked excluded)
SELECT ROUND(100.0 * SUM(result = 'Pass') / SUM(result IN ('Pass','Fail')), 1) AS pass_rate_pct
FROM test_runs;

-- 2) Open defects by severity, most severe first
SELECT severity, COUNT(*) AS open_defects
FROM defects
WHERE status != 'Closed'
GROUP BY severity
ORDER BY CASE severity WHEN 'Critical' THEN 1 WHEN 'High' THEN 2
                       WHEN 'Medium' THEN 3 ELSE 4 END;

-- 3) Requirement traceability: every requirement, its test cases, latest result
SELECT tc.requirement_id, tc.id AS test_case_id, tc.title, tr.result
FROM test_cases tc
LEFT JOIN test_runs tr ON tr.test_case_id = tc.id
ORDER BY tc.requirement_id, tc.id;

-- 4) Failed or blocked cases that need a defect or a retest
SELECT tc.id, tc.title, tr.result
FROM test_cases tc
JOIN test_runs tr ON tr.test_case_id = tc.id
WHERE tr.result IN ('Fail', 'Blocked');

-- 5) Coverage check: requirements with no test case (should return no rows)
SELECT requirement_id FROM (SELECT 'REQ-001' AS requirement_id UNION SELECT 'REQ-002'
    UNION SELECT 'REQ-003' UNION SELECT 'REQ-004' UNION SELECT 'REQ-005' UNION SELECT 'REQ-006')
WHERE requirement_id NOT IN (SELECT requirement_id FROM test_cases);
