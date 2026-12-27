"""Run a search algorithm and measure its performance."""
import time
import tracemalloc

from .abd import dfs
from .hamza import bfs
from .joulie import astar
from .kheir import ucs
from .models import SearchStats, SolveResult
from .timetable import SearchTimeout, Timetable
from .zienab import dfs_recursive

ALGORITHMS = {
    "recursive": ("DFS (recursive, backtracking)", lambda s: dfs_recursive(s, set())),
    "dfs": ("DFS (iterative)", dfs),
    "bfs": ("BFS", bfs),
    "ucs": ("UCS", ucs),
    "astar": ("A*", lambda s: astar(s, type(s).heuristic)),
}


def solve(problem, algorithm="recursive", time_limit=20.0):
    """Return the solve result and the goal state, if one was found."""
    goal, status = None, "infeasible"
    tracemalloc.start()
    began = time.perf_counter()
    try:
        start = Timetable.load_problem(problem, time_limit)
        try:
            if not start.quick_infeasibility_check():
                goal = ALGORITHMS[algorithm][1](start)
                status = "solved" if goal else "infeasible"
        except SearchTimeout:
            status = "timeout"
        stats = SearchStats(start.meter.nodes, start.meter.backtracks,
                            (time.perf_counter() - began) * 1000,
                            tracemalloc.get_traced_memory()[1] / 1024)
    finally:
        tracemalloc.stop()
    placements = list(goal.assignments.values()) if goal else []
    return SolveResult(status, placements, stats), goal
