"""
صنف المسألة Timetable (مكتمل — لا يعدَّل)
=========================================
كل كائن من Timetable حالة واحدة في فضاء البحث (جدول جزئي)، ويعرف أباه
والإجراء الذي أنتجه. يتكوّن من خمسة أجزاء، كل جزء في ملف صاحبه:

    ModelingPart      hamza.py    الجلسات والزمن
    StatePart         abd.py      الانتقال والهدف والمسار
    ConstraintsPart   kheir.py    القيود الصلبة
    SuccessorsPart    joulie.py   القيم الممكنة والحالات التالية
    BacktrackingPart  zienab.py   ترتيب البحث والتحقق
"""
import time

from .abd import StatePart
from .hamza import ModelingPart
from .joulie import SuccessorsPart
from .kheir import ConstraintsPart
from .models import DAY_START_MINUTES, DAYS
from .zienab import BacktrackingPart


class SearchTimeout(Exception):
    pass


class Meter:
    """عدّاد مشترك بين كل حالات عملية بحث واحدة."""

    def __init__(self, time_limit=None):
        self.nodes = 0          # الحالات المولدة
        self.backtracks = 0
        self.deadline = time.perf_counter() + time_limit if time_limit else None

    def tick(self):
        self.nodes += 1
        if self.deadline and time.perf_counter() > self.deadline:
            raise SearchTimeout


class Timetable(ModelingPart, StatePart, ConstraintsPart, SuccessorsPart, BacktrackingPart):

    def __init__(self, parent, problem, sessions, assignments, action="Start", meter=None):
        self.parent = parent
        self.problem = problem
        self.sessions = sessions                  # {id: Session} مشترك بين الحالات
        self.assignments = dict(assignments)      # {id: Placement} نسخة خاصة بالحالة
        self.action = action
        self.cost = 1
        self.meter = parent.meter if parent else (meter or Meter())
        if parent:
            self.meter.tick()

    @classmethod
    def load_problem(cls, problem, time_limit=None):
        """الحالة الابتدائية: جدول فارغ."""
        sessions = {s.id: s for s in cls.build_sessions(problem)}
        return cls(None, problem, sessions, {}, meter=Meter(time_limit))

    @property
    def unassigned(self):
        return [sid for sid in self.sessions if sid not in self.assignments]

    def __str__(self):
        lines = []
        for p in sorted(self.assignments.values(), key=lambda p: (DAYS.index(p.day), p.start)):
            begin = DAY_START_MINUTES + 60 * p.start
            end = begin + 60 * self.sessions[p.session_id].duration
            lines.append(f"{p.day}  {begin // 60:02}:{begin % 60:02}-{end // 60:02}:{end % 60:02}"
                         f"  {p.session_id:<12} {p.room_id}")
        return "\n".join(lines) or "(empty timetable)"

    def __eq__(self, other):
        return isinstance(other, Timetable) and self.state_key() == other.state_key()

    def __hash__(self):
        return hash(self.state_key())

    def print_path(self, show_all=False):
        path = self.get_path()
        print(f"Solved in {len(path) - 1} moves.")
        if show_all:
            for index, state in enumerate(path):
                print(f"\n{index}. {state.action}:")
                print(state)
        else:
            print(self)
