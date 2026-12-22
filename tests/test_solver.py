"""تشغيل كل حالات الاختبار:  python -m unittest discover -s tests -v

تفشل الحالات الصالحة شكلياً برسالة TODO إلى أن يكمل الفريق الدوال.
"""
import unittest

from app import schema
from app.core import search, sessions, state
from app.server import load_cases


class TestCases(unittest.TestCase):
    def test_all_cases(self):
        for case in load_cases():
            with self.subTest(case=case["id"]):
                if case["expected"] == "invalid":
                    self.assertTrue(schema.validate(case["data"]))
                    continue
                problem = schema.load_problem(case["data"])
                result = search.measure(problem, 20.0)
                self.assertEqual(result.status, case["expected"])
                if result.status == "solved":
                    built = sessions.build_sessions(problem)
                    self.assertEqual(len(result.placements), len(built))
                    self.assertEqual(state.validate_solution(problem, built, result.placements), [])


if __name__ == "__main__":
    unittest.main()
