import unittest

from app.core.zienab import BacktrackingPart, dfs_recursive
from app.core.models import Session, Placement
from types import SimpleNamespace


def make_session(session_id, duration):
    return Session(
        id=session_id,
        course_id="course1",
        kind="lecture",
        year=4,
        specializations=("AI",),
        instructor_id="doctor1",
        duration=duration,
    )


class FakeTimetable(BacktrackingPart):

    def __init__(self):
        self.sessions = {
            "A": make_session("A", 2),
            "B": make_session("B", 3),
            "C": make_session("C", 2),
        }

        self.assignments = {}

        self.candidates = {
            "A": [
                Placement("A", "mon", 2, "R1"),
                Placement("A", "sun", 1, "R1"),
            ],
            "B": [
                Placement("B", "sun", 3, "R1"),
                Placement("B", "mon", 0, "R1"),
            ],
            "C": [],
        }

    @property
    def unassigned(self):
        return [
            sid for sid in self.sessions
            if sid not in self.assignments
        ]

    def get_candidate_values(self, session_id):
        return self.candidates[session_id]


class TestSelectVariable(unittest.TestCase):

    def test_selects_fewest_candidates(self):
        state = FakeTimetable()
        state.candidates["C"] = [
            Placement("C", "sun", 0, "R1")
        ]

        self.assertEqual(state.select_variable(), "C")

    def test_tie_breaks_by_longest_duration(self):
        state = FakeTimetable()

        state.candidates["C"] = [
            Placement("C", "sun", 0, "R1")
        ]

        state.candidates["A"] = [
            Placement("A", "sun", 0, "R1")
        ]

        state.candidates["B"] = [
            Placement("B", "sun", 0, "R1")
        ]

        self.assertEqual(state.select_variable(), "B")


class TestOrderValues(unittest.TestCase):

    def test_earliest_day_first(self):
        state = FakeTimetable()
        result = state.order_values("A")

        self.assertEqual(
            [(p.day, p.start) for p in result],
            [("sun", 1), ("mon", 2)]
        )

    def test_earliest_start_first_same_day(self):
        state = FakeTimetable()

        state.candidates["A"] = [
            Placement("A", "sun", 4, "R1"),
            Placement("A", "sun", 1, "R1"),
        ]

        result = state.order_values("A")

        self.assertEqual(
            [p.start for p in result],
            [1, 4]
        )


class TestHasDeadEnd(unittest.TestCase):

    def test_dead_end_exists(self):
        state = FakeTimetable()
        self.assertTrue(state.has_dead_end())

    def test_no_dead_end(self):
        state = FakeTimetable()

        state.candidates["C"] = [
            Placement("C", "sun", 0, "R1")
        ]

        self.assertFalse(state.has_dead_end())
class FakeValidationState:

    def __init__(self, session_ids, valid_ids, assignments=None):
        self.sessions = {
            sid: make_session(sid, 2)
            for sid in session_ids
        }
        self.valid_ids = valid_ids
        self.assignments = assignments or {}

    @property
    def unassigned(self):
        return [
            sid for sid in self.sessions
            if sid not in self.assignments
        ]

    def can_place(self, placement):
        return (
            placement.session_id in self.valid_ids
            and placement.session_id not in self.assignments
        )

    def place(self, placement):
        new_assignments = self.assignments.copy()
        new_assignments[placement.session_id] = placement

        return FakeValidationState(
            list(self.sessions),
            self.valid_ids,
            new_assignments
        )


class FakeValidator(BacktrackingPart):

    @classmethod
    def load_problem(cls, problem):
        return FakeValidationState(
            problem["session_ids"],
            problem["valid_ids"]
        )


class TestValidateSolution(unittest.TestCase):

    def test_valid_complete_solution(self):
        problem = {
            "session_ids": ["A", "B"],
            "valid_ids": {"A", "B"}
        }

        placements = [
            Placement("A", "sun", 0, "R1"),
            Placement("B", "sun", 2, "R1")
        ]

        result = FakeValidator.validate_solution(
            problem, placements
        )

        self.assertEqual(result, [])

    def test_unknown_session(self):
        problem = {
            "session_ids": ["A"],
            "valid_ids": {"A"}
        }

        placements = [
            Placement("X", "sun", 0, "R1")
        ]

        result = FakeValidator.validate_solution(
            problem, placements
        )

        self.assertTrue(
            any("Unknown session" in error for error in result)
        )

    def test_invalid_placement(self):
        problem = {
            "session_ids": ["A"],
            "valid_ids": set()
        }

        placements = [
            Placement("A", "sun", 0, "R1")
        ]

        result = FakeValidator.validate_solution(
            problem, placements
        )

        self.assertTrue(
            any("Invalid placement" in error for error in result)
        )

    def test_missing_session(self):
        problem = {
            "session_ids": ["A", "B"],
            "valid_ids": {"A", "B"}
        }

        placements = [
            Placement("A", "sun", 0, "R1")
        ]

        result = FakeValidator.validate_solution(
            problem, placements
        )

        self.assertIn("Unassigned session: B", result)


class FakeNode:

    def __init__(self, name, final=False, children=None):
        self.name = name
        self.final = final
        self.children = children or []
        self.meter = SimpleNamespace(backtracks=0)

    def is_final_state(self):
        return self.final

    def get_possible_next_states(self):
        return self.children


class TestDFSRecursive(unittest.TestCase):

    def test_returns_final_state(self):
        node = FakeNode("solution", final=True)

        result = dfs_recursive(node, set())

        self.assertIs(result, node)

    def test_stops_if_already_visited(self):
        node = FakeNode("A")

        result = dfs_recursive(node, {node})

        self.assertIsNone(result)

    def test_finds_solution_in_child(self):
        solution = FakeNode("solution", final=True)
        root = FakeNode("root", children=[solution])

        result = dfs_recursive(root, set())

        self.assertIs(result, solution)

    def test_increments_backtracks_after_failed_child(self):
        dead_end = FakeNode("dead_end")
        solution = FakeNode("solution", final=True)

        root = FakeNode(
            "root",
            children=[dead_end, solution]
        )

        result = dfs_recursive(root, set())

        self.assertIs(result, solution)
        self.assertEqual(root.meter.backtracks, 1)

if __name__ == "__main__":
    unittest.main()
