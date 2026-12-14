"""Unit tests for saucedemo_report using small temporary CSV fixtures."""
import os
import tempfile
import unittest

from saucedemo_report import load_db, pass_rate, defects_by_severity

CASES = """id,module,account,title,expected,actual,result
SD-01,Login,standard_user,Valid login,Inventory shown,Inventory shown,Pass
SD-02,Inventory,problem_user,Sort Z to A,Order reverses,Order unchanged,Fail
SD-03,Cart,standard_user,Add item,Badge shows 1,Badge shows 1,Pass
SD-04,Checkout,problem_user,Enter last name,Name accepted,Field stays empty,Fail
"""
DEFECTS = """id,test_case_id,module,account,title,severity,status,steps,expected,actual
DEF-01,SD-02,Inventory,problem_user,Sort does not reorder,High,New,Sort Z to A,Reversed,Unchanged
DEF-02,SD-04,Checkout,problem_user,Last name field rejects input,Critical,New,Type last name,Accepted,Empty
"""


class TestSauceDemoReport(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.cases = os.path.join(self.dir, "cases.csv")
        self.defects = os.path.join(self.dir, "defects.csv")
        open(self.cases, "w").write(CASES)
        open(self.defects, "w").write(DEFECTS)
        self.conn = load_db(self.cases, self.defects)

    def test_pass_rate(self):
        self.assertEqual(pass_rate(self.conn), 50.0)

    def test_defects_by_severity_order(self):
        self.assertEqual(defects_by_severity(self.conn),
                         [("Critical", 1), ("High", 1)])


if __name__ == "__main__":
    unittest.main()
