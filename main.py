"""تشغيل الخوارزميات من الطرفية:  python main.py --case easy --algorithm recursive"""
import argparse

from app import schema
from app.core import runner
from app.server import load_cases


def run(name, algorithm, problem, show_all=False):
    print(f"===== {name} =====")
    try:
        result, goal = runner.solve(problem, algorithm)
    except NotImplementedError as error:
        print(error, end="\n\n")
        return
    if goal is None:
        print("No solution." if result.status == "infeasible" else "Time limit reached.")
    else:
        goal.print_path(show_all=show_all)
    s = result.stats
    print(f"nodes={s.nodes} backtracks={s.backtracks} time={s.time_ms:.1f}ms memory={s.memory_kb:.0f}KB\n")


def main():
    cases = {c["id"]: c for c in load_cases()}
    parser = argparse.ArgumentParser(description="Smart Timetable: Search Algorithms")
    parser.add_argument("--algorithm", choices=(*runner.ALGORITHMS, "all"), default="recursive")
    parser.add_argument("--case", choices=tuple(cases), default="easy")
    parser.add_argument("--show-all", action="store_true")
    args = parser.parse_args()

    try:
        problem = schema.load_problem(cases[args.case]["data"])
    except schema.ValidationError as error:
        print(f"Invalid input: {error}")
        return

    for algorithm, (name, _) in runner.ALGORITHMS.items():
        if args.algorithm in (algorithm, "all"):
            run(name, algorithm, problem, args.show_all)


if __name__ == "__main__":
    main()
