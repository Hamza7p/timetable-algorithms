
"""
Part 5: Backtracking DFS and validation. Owner: Zienab.
"""

from .models import DAYS


class BacktrackingPart:

    def select_variable(self) -> str:
        """Select the next session using MRV.

        Choose the unassigned session with the fewest candidate values.
        Break ties by choosing the longest duration.
        """

        if not self.unassigned:
            return None

        best_session = None
        best_count = float("inf")
        best_duration = -1

        for session_id in self.unassigned:
            candidates = self.get_candidate_values(session_id)
            candidate_count = len(candidates)

            duration = self.sessions[session_id].duration

            if (
                candidate_count < best_count
                or (
                    candidate_count == best_count
                    and duration > best_duration
                )
            ):
                best_session = session_id
                best_count = candidate_count
                best_duration = duration

        return best_session

    def order_values(self, session_id: str) -> list:
        """Order candidate placements from earliest to latest."""

        candidates = self.get_candidate_values(session_id)

        return sorted(
            candidates,
            key=lambda p: (
                DAYS.index(p.day),
                p.start,
                p.room_id
            )
        )

    def has_dead_end(self) -> bool:
        """Return True if an unassigned session has no candidate."""

        for session_id in self.unassigned:
            if not self.get_candidate_values(session_id):
                return True

        return False

    @classmethod
    def validate_solution(cls, problem, placements) -> list:
        """Verify a completed timetable."""

        violations = []

        state = cls.load_problem(problem)

        for placement in placements:

            if placement.session_id not in state.sessions:
                violations.append(
                    f"Unknown session: {placement.session_id}"
                )
                continue

            if not state.can_place(placement):
                violations.append(
                    f"Invalid placement for session: {placement.session_id}"
                )
                continue

            state = state.place(placement)

        for session_id in state.unassigned:
            violations.append(
                f"Unassigned session: {session_id}"
            )

        return violations


# ============================================================================
# Recursive Depth-First Search with Backtracking
# ============================================================================

def dfs_recursive(current, visited):
    """Recursive depth-first search with backtracking."""

    # If this state was already visited, stop this branch.
    if current in visited:
        return None

    # Remember the current state.
    visited.add(current)

    # If all sessions are scheduled, we found a solution.
    if current.is_final_state():
        return current

    # Explore successor states one by one.
    for child in current.get_possible_next_states():

        result = dfs_recursive(child, visited)

        # Return the first solution we find.
        if result is not None:
            return result

        # This successor did not lead to a solution.
        current.meter.backtracks += 1

    # No successor led to a solution.
    return None

