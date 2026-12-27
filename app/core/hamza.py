"""
Part 1: Session and time modeling, plus BFS. Owner: Hamza.
"""
from collections import deque  # Required by bfs.
from typing import List

from .models import SLOTS_PER_DAY, Availability, Problem, Session


class ModelingPart:

    @staticmethod
    def build_sessions(problem: Problem) -> List[Session]:
        """Expand courses into sessions.

        Create one "<course>:L" lecture per course and one "<course>:P<g>"
        session per lab group g. Assign its engineer using
        lab_instructors[(g - 1) % instructor_count].
        """
        # // TODO Hamza
        raise NotImplementedError("TODO Hamza: build_sessions")

    @staticmethod
    def times_overlap(day_a, start_a, dur_a, day_b, start_b, dur_b) -> bool:
        """Check whether two time blocks overlap.

        Intervals are half-open, so adjacent sessions do not overlap.
        """
        # // TODO Hamza
        raise NotImplementedError("TODO Hamza: times_overlap")

    @staticmethod
    def students_overlap(a: Session, b: Session) -> bool:
        """Check whether two sessions share students.

        Different years or disjoint specializations never overlap. A lecture
        overlaps with any session in the same cohort. For the same course,
        only the same lab group overlaps. Otherwise, group g of N covers
        [(g - 1) / N, g / N); groups overlap when those ranges intersect.
        """
        # // TODO Hamza
        raise NotImplementedError("TODO Hamza: students_overlap")

    @staticmethod
    def fits_availability(available: Availability, day, start, dur) -> bool:
        """Check whether the whole time block is available.

        None means always available. The session must fit within the day.
        """
        # // TODO Hamza
        raise NotImplementedError("TODO Hamza: fits_availability")


# ============================================================================
# Breadth-First Search
# ============================================================================

def bfs(start):
    """Breadth-first search.

    Start with queue = deque([start]) and visited = {start}. Return the first
    state satisfying is_final_state, or None if the queue becomes empty.
    """
    # // TODO Hamza
    raise NotImplementedError("TODO Hamza: bfs")
