"""
Part 4: Successor states and A*. Owner: Joulie.
"""
import heapq  # Required by astar.
from itertools import count
from typing import List, Optional

from .models import DAYS, SLOTS_PER_DAY, Placement


class SuccessorsPart:

    def get_candidate_values(self, session_id: str) -> List[Placement]:
        """Return placements allowed for a session in this state.

        Include each (day, start, room) accepted by self.can_place.
        """
        # // TODO Joulie
        raise NotImplementedError("TODO Joulie: get_candidate_values")

    def get_possible_next_states(self) -> list:
        """Return successor states.

        Avoid branching over every session, which would generate the same
        timetable in different orders. Select a session, then place each
        candidate from self.order_values(session_id). Return [] on a dead end.
        """
        # // TODO Joulie
        raise NotImplementedError("TODO Joulie: get_possible_next_states")

    def quick_infeasibility_check(self) -> Optional[str]:
        """Detect infeasibility before search.

        Return a reason or None. Check for sessions without candidates,
        instructors with insufficient availability, or cohorts with more
        than 45 lecture hours.
        """
        # // TODO Joulie
        raise NotImplementedError("TODO Joulie: quick_infeasibility_check")

    def heuristic(self) -> int:
        """Estimate the remaining cost.

        The number of unassigned sessions is admissible because each step
        schedules exactly one session.
        """
        # // TODO Joulie
        raise NotImplementedError("TODO Joulie: heuristic")


# ============================================================================
# A*
# ============================================================================

def astar(start, heuristic):
    """A* search.

    Push (g + h, counter, g, state). Compare g (not g + h) with best[state]
    when removing an entry, or valid states may be skipped.
    """
    # // TODO Joulie
    raise NotImplementedError("TODO Joulie: astar")
