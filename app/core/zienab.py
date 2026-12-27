"""
Part 5: Backtracking DFS and validation. Owner: Zienab.
"""


class BacktrackingPart:

    def select_variable(self) -> str:
        """Select the next session using minimum remaining values (MRV).

        Choose the unassigned session with the fewest get_candidate_values.
        Break ties by choosing the longest duration.
        """
        # // TODO Zienab
        raise NotImplementedError("TODO Zienab: select_variable")

    def order_values(self, session_id: str) -> list:
        """Order candidate placements.

        Try the earliest placements first; least-constraining-value ordering
        can be added later.
        """
        # // TODO Zienab
        raise NotImplementedError("TODO Zienab: order_values")

    def has_dead_end(self) -> bool:
        """Perform forward checking.

        Return True if an unassigned session has no possible value.
        """
        # // TODO Zienab
        raise NotImplementedError("TODO Zienab: has_dead_end")

    @classmethod
    def validate_solution(cls, problem, placements) -> list:
        """Verify a completed timetable.

        Start with cls.load_problem(problem) and apply placements one by one
        using can_place and place. Return the violations, or an empty list.
        """
        # // TODO Zienab
        raise NotImplementedError("TODO Zienab: validate_solution")


# ============================================================================
# Recursive Depth-First Search with Backtracking
# ============================================================================

def dfs_recursive(current, visited):
    """Recursive depth-first search with backtracking.

    Return None if current is visited. Otherwise add it to visited and return
    it if final. Recursively visit successors and return the first solution.
    Increment current.meter.backtracks when a successor fails.
    """
    # // TODO Zienab
    raise NotImplementedError("TODO Zienab: dfs_recursive")
