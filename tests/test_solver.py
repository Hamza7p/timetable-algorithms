"""تشغيل كل حالات الاختبار:  python -m unittest discover -s tests -v

تفشل الحالات الصالحة شكلياً برسالة TODO إلى أن يكمل الفريق الدوال.
"""
import unittest

from app import schema
from app.core import runner
from app.core.timetable import Timetable
from app.server import load_cases


class TestCases(unittest.TestCase):
    def test_all_cases(self):
        for case in load_cases():
            with self.subTest(case=case["id"]):
                if case["expected"] == "invalid":
                    self.assertTrue(schema.validate(case["data"]))
                    continue
                problem = schema.load_problem(case["data"])
                result, _ = runner.solve(problem)
                self.assertEqual(result.status, case["expected"])
                if result.status == "solved":
                    self.assertEqual(len(result.placements), len(Timetable.build_sessions(problem)))
                    self.assertEqual(Timetable.validate_solution(problem, result.placements), [])


if __name__ == "__main__":
    unittest.main()
