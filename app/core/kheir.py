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
        session = self.sessions[p.session_id]
        for placed in self.assignments.values():
            other = self.sessions[placed.session_id]
            if self.times_overlap(p.day, p.start, session.duration,
                                  placed.day, placed.start, other.duration):
                if self.students_overlap(session, other):
                    return False
        return True

    def no_resource_conflict(self, p: Placement) -> bool:
        """Constraints 2 and 3: prevent instructor and room conflicts."""
        session = self.sessions[p.session_id]
        for placed in self.assignments.values():
            other = self.sessions[placed.session_id]
            if p.room_id == placed.room_id or session.instructor_id == other.instructor_id:
                if self.times_overlap(p.day, p.start, session.duration,
                                      placed.day, placed.start, other.duration):
                    return False
        return True

    def room_type_matches(self, p: Placement) -> bool:
        """Constraint 4: lectures use halls and labs use labs."""
        kind = self.sessions[p.session_id].kind
        room_type = self.problem.rooms[p.room_id].type
        return (kind, room_type) in (("lecture", "hall"), ("lab", "lab"))

    def within_availability(self, p: Placement) -> bool:
        """Constraints 5 and 6: instructor and room availability.

        Call self.fits_availability for both resources.
        """
        session = self.sessions[p.session_id]
        instructor = self.problem.instructors[session.instructor_id]
        room = self.problem.rooms[p.room_id]
        return (
            self.fits_availability(instructor.available, p.day, p.start, session.duration)
            and self.fits_availability(room.available, p.day, p.start, session.duration)
        )

    def can_place(self, p: Placement) -> bool:
        """Apply all hard constraints together.

        Reject an already-scheduled session, then check constraints from
        least expensive to most expensive.
        """
        return (
            p.session_id not in self.assignments
            and self.room_type_matches(p)
            and self.within_availability(p)
            and self.no_resource_conflict(p)
            and self.no_student_conflict(p)
        )


# ============================================================================
# UCS
# ============================================================================

def ucs(start):
    """Uniform-cost search.

    Initialize frontier = [(0, next(counter), start)] and best = {start: 0}.
    Each child costs current_cost + child.cost.
    """
    counter = count()
    frontier = [(0, next(counter), start)]
    best = {start: 0}

    while frontier:
        cost, _, current = heapq.heappop(frontier)
        if cost > best[current]:
            continue
        if current.is_final_state():
            return current

        for child in current.get_possible_next_states():
            new_cost = cost + child.cost
            if child not in best or new_cost < best[child]:
                best[child] = new_cost
                heapq.heappush(frontier, (new_cost, next(counter), child))

    return None
