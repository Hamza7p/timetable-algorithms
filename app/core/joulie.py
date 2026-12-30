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

        candidates = []
        duration = self.sessions[session_id].duration

        for day in DAYS:
            for start in range(SLOTS_PER_DAY - duration + 1):
                for room_id in self.problem.rooms:
                    p = Placement(session_id, day, start, room_id)

                    if self.can_place(p):
                        candidates.append(p)

        return candidates

    def get_possible_next_states(self) -> list:
        """Return successor states.

        Avoid branching over every session, which would generate the same
        timetable in different orders. Select a session, then place each
        candidate from self.order_values(session_id). Return [] on a dead end.
        """

        if self.is_final_state() or self.has_dead_end():
            return []

        session_id = self.select_variable()
        next_states = []

        for placement in self.order_values(session_id):
            new_state = self.place(placement)
            next_states.append(new_state)

        return next_states

    def quick_infeasibility_check(self) -> Optional[str]:
        """Detect infeasibility before search.

        Return a reason or None. Check for sessions without candidates,
        instructors with insufficient availability, or cohorts with more
        than 45 lecture hours.
        """
        instructor_hours = {}
        cohort_hours = {}

        for session_id, session in self.sessions.items():
            if not self.get_candidate_values(session_id):
                return f"No valid placement for {session_id}"

            instructor = session.instructor_id
            instructor_hours[instructor] = (
                instructor_hours.get(instructor, 0) + session.duration
            )

            if session.kind == "lecture":
                for spec in session.specializations:
                    key = (session.year, spec)
                    cohort_hours[key] = (
                        cohort_hours.get(key, 0) + session.duration
                    )

        for instructor_id, hours in instructor_hours.items():
            instructor = self.problem.instructors[instructor_id]

            if instructor.available is None:
                available_hours = len(DAYS) * SLOTS_PER_DAY
            else:
                available_hours = sum(
                    len(slots) for slots in instructor.available.values()
                )

            if hours > available_hours:
                return f"Insufficient availability for {instructor_id}"

        for cohort, hours in cohort_hours.items():
            if hours > len(DAYS) * SLOTS_PER_DAY:
                return f"Too many lecture hours for {cohort}"

        return None

    def heuristic(self) -> int:
        """Estimate the remaining cost.

        The number of unassigned sessions is admissible because each step
        schedules exactly one session.
        """
        return len(self.unassigned)


# ============================================================================
# A*
# ============================================================================

def astar(start, heuristic):
    """A* search.

    Push (g + h, counter, g, state). Compare g (not g + h) with best[state]
    when removing an entry, or valid states may be skipped.
    """
    counter = count()
    queue = []
    best = {start: 0}

    heapq.heappush(queue, (heuristic(start), next(counter), 0, start))

    while queue:
        _, _, g, current = heapq.heappop(queue)

        if g > best[current]:
            continue

        if current.is_final_state():
            return current

        for child in current.get_possible_next_states():
            new_g = g + child.cost

            if child not in best or new_g < best[child]:
                best[child] = new_g
                f = new_g + heuristic(child)

                heapq.heappush(
                    queue, (f, next(counter), new_g, child)
                )

    return None
