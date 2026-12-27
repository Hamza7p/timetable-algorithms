"""Shared data structures for the weekly timetable search problem.

The initial state is an empty timetable. Each transition places one remaining
session in a day, start time, and room while satisfying all hard constraints.
The goal state has no unassigned sessions. The search algorithms are implemented
in the team modules and composed by timetable.py.
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple

DAYS: Tuple[str, ...] = ("sun", "mon", "tue", "wed", "thu")
SLOTS_PER_DAY = 9          # From 8:30 to 17:30 in one-hour slots (0..8).
DAY_START_MINUTES = 8 * 60 + 30
SPECIALIZATIONS = ("AI", "SE", "NET")
YEARS = (4, 5)

# Availability maps each day to a set of slot indices; None means always available.
Availability = Optional[Dict[str, Set[int]]]


@dataclass(frozen=True)
class Room:
    id: str
    type: str                      # "hall" or "lab".
    available: Availability = None


@dataclass(frozen=True)
class Instructor:
    id: str
    role: str                      # "doctor" | "engineer"
    available: Availability = None # Required availability (a hard constraint).
    preferred: Availability = None # Preferred availability (a future soft constraint).


@dataclass(frozen=True)
class Course:
    id: str
    year: int
    specializations: Tuple[str, ...]
    lecture_instructor: str
    lecture_duration: int          # 2 or 3 hours.
    lab_groups: int                # Number of lab groups.
    lab_duration: int              # 2 or 3 hours.
    lab_instructors: Tuple[str, ...]


@dataclass(frozen=True)
class Session:
    """A lecture or a lab session for one group."""
    id: str                        # For example, "ml:L" or "ml:P2".
    course_id: str
    kind: str                      # "lecture" | "lab"
    year: int
    specializations: Tuple[str, ...]
    instructor_id: str
    duration: int
    group: Optional[int] = None    # Lab group number, starting at 1.
    groups_total: int = 0


@dataclass(frozen=True)
class Placement:
    """Assignment of a session to a day, start time, and room."""
    session_id: str
    day: str
    start: int
    room_id: str


@dataclass
class Problem:
    rooms: Dict[str, Room]
    instructors: Dict[str, Instructor]
    courses: Dict[str, Course]


@dataclass
class SearchStats:
    nodes: int = 0                 # Number of generated states.
    backtracks: int = 0
    time_ms: float = 0.0
    memory_kb: float = 0.0


@dataclass
class SolveResult:
    status: str                    # "solved" | "infeasible" | "timeout"
    placements: List[Placement] = field(default_factory=list)
    stats: SearchStats = field(default_factory=SearchStats)
