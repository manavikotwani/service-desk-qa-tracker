"""Unit tests for qa_tracker. Run: python3 -m unittest -v"""
import unittest
from qa_tracker import build_db, pass_rate, open_defects_by_severity, traceability


class TestQaTracker(unittest.TestCase):
    def setUp(self):
        self.conn = build_db()

    def test_sample_data_loaded(self):
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM test_cases").fetchone()[0], 12)

    def test_pass_rate_excludes_blocked(self):
        # 9 pass, 2 fail, 1 blocked -> 9/11 = 81.8%
        self.assertEqual(pass_rate(self.conn), 81.8)

    def test_open_defects_grouped_by_severity(self):
        self.assertEqual(open_defects_by_severity(self.conn), [("High", 1), ("Medium", 2)])

    def test_every_requirement_has_a_test_case(self):
        reqs = {row[0] for row in traceability(self.conn)}
        self.assertEqual(reqs, {"REQ-001","REQ-002","REQ-003","REQ-004","REQ-005","REQ-006"})

    def test_negative_hours_case_is_high_priority(self):
        row = self.conn.execute(
            "SELECT priority FROM test_cases WHERE title LIKE '%negative%'"
        ).fetchone()
        self.assertEqual(row[0], "High")


if __name__ == "__main__":
    unittest.main()
