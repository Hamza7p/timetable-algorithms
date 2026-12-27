"""
Part 2: State transitions and iterative DFS. Owner: Abd.
"""
from .models import Placement


class StatePart:

    def is_final_state(self) -> bool:
        """Return whether every session has been assigned."""
        # // TODO Abd
        raise NotImplementedError("TODO Abd: is_final_state")

    def place(self, placement: Placement):
        """Return a new child state.

        Do not modify self. Copy assignments, add the placement, and return
        type(self)(self, self.problem, self.sessions, assignments, action),
        where action describes the transition.
        """
        # // TODO Abd
        raise NotImplementedError("TODO Abd: place")

    def state_key(self):
        """Return a hashable identity for this state.

        Assignment order does not matter; use a frozenset of assignments.
        """
        # // TODO Abd
        raise NotImplementedError("TODO Abd: state_key")

    def get_path(self) -> list:
        """Return the states from the initial state to this one.

        Follow parent links to None, then reverse the collected path.
        """
        # // TODO Abd
        raise NotImplementedError("TODO Abd: get_path")


# ============================================================================
# Iterative Depth-First Search
# ============================================================================

def dfs(start):
    """Iterative depth-first search.

    Start with stack = [start] and visited = set(). Return a goal state or None.
    """
    # // TODO Abd
    raise NotImplementedError("TODO Abd: dfs")
