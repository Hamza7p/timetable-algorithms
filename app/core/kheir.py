"""
Part 3: Hard constraints and UCS. Owner: Kheir.

Each constraint method returns True when the new placement is acceptable.
"""
import heapq  # Required by ucs.
from itertools import count

from .models import Placement


class ConstraintsPart:

    def no_student_conflict(self, p: Placement) -> bool:
        """Constraint 1: prevent student conflicts.

        Use self.times_overlap and self.students_overlap.
        """
        # // TODO Kheir
        raise NotImplementedError("TODO Kheir: no_student_conflict")

    def no_resource_conflict(self, p: Placement) -> bool:
        """Constraints 2 and 3: prevent instructor and room conflicts."""
        # // TODO Kheir
        raise NotImplementedError("TODO Kheir: no_resource_conflict")

    def room_type_matches(self, p: Placement) -> bool:
        """Constraint 4: lectures use halls and labs use labs."""
        # // TODO Kheir
        raise NotImplementedError("TODO Kheir: room_type_matches")

    def within_availability(self, p: Placement) -> bool:
        """Constraints 5 and 6: instructor and room availability.

        Call self.fits_availability for both resources.
        """
        # // TODO Kheir
        raise NotImplementedError("TODO Kheir: within_availability")

    def can_place(self, p: Placement) -> bool:
        """Apply all hard constraints together.

        Reject an already-scheduled session, then check constraints from
        least expensive to most expensive.
        """
        # // TODO Kheir
        raise NotImplementedError("TODO Kheir: can_place")


# ============================================================================
# UCS
# ============================================================================

def ucs(start):
    """Uniform-cost search.

    Initialize frontier = [(0, next(counter), start)] and best = {start: 0}.
    Each child costs current_cost + child.cost.
    """
    # // TODO Kheir
    raise NotImplementedError("TODO Kheir: ucs")
