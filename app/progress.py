"""Read core files and report TODO progress to the dashboard."""
import ast
import re
from pathlib import Path

CORE = Path(__file__).resolve().parent / "core"
FILES = ("hamza.py", "abd.py", "kheir.py", "joulie.py", "zienab.py")
TASK_TITLES = {
    "build_sessions": "taskBuildSessions",
    "times_overlap": "taskTimesOverlap",
    "students_overlap": "taskStudentsOverlap",
    "fits_availability": "taskFitsAvailability",
    "bfs": "taskBfs",
    "is_final_state": "taskIsFinalState",
    "place": "taskPlace",
    "state_key": "taskStateKey",
    "get_path": "taskGetPath",
    "dfs": "taskDfs",
    "no_student_conflict": "taskNoStudentConflict",
    "no_resource_conflict": "taskNoResourceConflict",
    "room_type_matches": "taskRoomTypeMatches",
    "within_availability": "taskWithinAvailability",
    "can_place": "taskCanPlace",
    "ucs": "taskUcs",
    "get_candidate_values": "taskGetCandidateValues",
    "get_possible_next_states": "taskGetPossibleNextStates",
    "quick_infeasibility_check": "taskQuickInfeasibilityCheck",
    "heuristic": "taskHeuristic",
    "astar": "taskAstar",
    "select_variable": "taskSelectVariable",
    "order_values": "taskOrderValues",
    "has_dead_end": "taskHasDeadEnd",
    "validate_solution": "taskValidateSolution",
    "dfs_recursive": "taskDfsRecursive",
}


def tasks():
    out = []
    for name in FILES:
        source = (CORE / name).read_text(encoding="utf-8")
        owner = re.search(r"Owner:\s*(\w+)", source).group(1)
        try:
            tree = ast.parse(source)
        except SyntaxError:
            out.append({"file": name, "owner": owner, "function": "syntax error",
                        "title_key": "taskSyntaxError", "done": False})
            continue
        nodes = []
        for node in tree.body:  # Include module-level functions and class methods.
            nodes += node.body if isinstance(node, ast.ClassDef) else [node]
        for node in nodes:
            if not isinstance(node, ast.FunctionDef) or node.name.startswith("_"):
                continue
            pending = any(
                isinstance(n, ast.Raise) and n.exc is not None
                and "NotImplementedError" in ast.dump(n.exc)
                for n in ast.walk(node))
            out.append({"file": name, "owner": owner, "function": node.name,
                        "title_key": TASK_TITLES[node.name], "done": not pending})
    return out
