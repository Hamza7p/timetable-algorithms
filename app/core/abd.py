"""
Part 2: State transitions and iterative DFS. Owner: Abd.
"""
from .models import Placement


class StatePart:

    def is_final_state(self) -> bool:
        """Return whether every session has been assigned."""
        return len(self.assignments) == len(self.sessions)

    def place(self, placement: Placement):
        """Return a new child state.

        Do not modify self. Copy assignments, add the placement, and return
        type(self)(self, self.problem, self.sessions, assignments, action),
        where action describes the transition.
        """
        new_assignments = dict(self.assignments)
        new_assignments[placement.session_id] = placement
        action = f"{placement.session_id} -> {placement.day} {placement.start} {placement.room_id}"
        return type(self)(self, self.problem, self.sessions, new_assignments, action)
        
    def state_key(self):
        """Return a hashable identity for this state.

        Assignment order does not matter; use a frozenset of assignments.
        """
        return frozenset(self.assignments.values())

    def get_path(self) -> list:
        """Return the states from the initial state to this one.

        Follow parent links to None, then reverse the collected path.
        """
        path = []
        state = self
        while state is not None:
            path.append(state)
            state = state.parent
        path.reverse()
        return path


# ============================================================================
# Iterative Depth-First Search
# ============================================================================

def dfs(start):
    """Iterative depth-first search."""

    stack = [start]
    visited = set()
    while stack:
        current = stack.pop()
        if current.is_final_state():
            return current
        if current in visited:
            continue
        visited.add(current)
        for child in reversed(current.get_possible_next_states()):
            if child not in visited:
                stack.append(child)
    return None
