"""Run all test cases.

Structurally valid cases fail with TODO until the team implements the algorithms.
"""
import unittest

from app import progress, schema
from app.core import runner
from app.core.timetable import Timetable
from app.server import load_cases


class TestCases(unittest.TestCase):
    def test_case_titles_have_both_translations(self):
        for case in load_cases():
            for key in (case["title_key"], case["description_key"]):
                self.assertIn(key, schema.LOCALIZATION["ar"])
                self.assertIn(key, schema.LOCALIZATION["en"])

    def test_validation_errors_use_localization_keys(self):
        case = next(case for case in load_cases() if case["id"] == "invalid_input")
        errors = schema.validate(case["data"])

        empty_error = schema.validate({"rooms": [], "instructors": [], "courses": []})[0]
        expected_ar = schema.LOCALIZATION["ar"]["validation_list_empty"].format(
            section=schema.LOCALIZATION["ar"]["rooms"])
        expected_en = schema.LOCALIZATION["en"]["validation_list_empty"].format(
            section=schema.LOCALIZATION["en"]["rooms"].lower())
        self.assertEqual(schema._validation_message(empty_error, "ar"), expected_ar)
        self.assertEqual(schema._validation_message(empty_error, "en"), expected_en)
        lecture_error = next(error for error in errors
                             if error["key"] == "validation_invalid_lecture_duration")
        self.assertEqual(lecture_error["params"], {"course": "ml"})
        with self.assertRaises(schema.ValidationError) as raised:
            schema.load_problem(case["data"])
        self.assertIn("lecture must be 2 or 3 hours", str(raised.exception))

    def test_dashboard_task_titles_have_both_translations(self):
        tasks = progress.tasks()
        self.assertTrue(tasks)
        for task in tasks:
            self.assertIn(task["title_key"], schema.LOCALIZATION["ar"])
            self.assertIn(task["title_key"], schema.LOCALIZATION["en"])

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
