"""
المرحلة 2: فضاء الحالات  —  المسؤول: Abd
"""
from typing import List

from .models import Placement, Problem, Session, State


def initial_state(sessions: List[Session]) -> State:
    """بناء الحالة الابتدائية (جدول فارغ) | Build the empty initial state"""
    # // TODO Abd
    raise NotImplementedError("TODO Abd: initial_state")


def apply(state: State, placement: Placement) -> None:
    """تطبيق انتقال: إضافة إسناد | Apply a move in place

    أضف الإسناد إلى assignments واحذف الجلسة من unassigned.
    """
    # // TODO Abd
    raise NotImplementedError("TODO Abd: apply")


def undo(state: State, session_id: str) -> None:
    """التراجع عن إسناد (Backtrack) | Undo a move in place"""
    # // TODO Abd
    raise NotImplementedError("TODO Abd: undo")


def is_goal(state: State) -> bool:
    """اختبار الهدف: اكتمال الجدول | Goal test"""
    # // TODO Abd
    raise NotImplementedError("TODO Abd: is_goal")


def validate_solution(problem: Problem, sessions: List[Session],
                      placements: List[Placement]) -> List[str]:
    """التحقق النهائي من الجدول الناتج | Verify the final timetable

    أعد قائمة المخالفات (قائمة فارغة = جدول صحيح). تأكد أن كل جلسة
    مجدولة مرة واحدة، وأن كل إسناد يحقق constraints.is_consistent
    مقارنةً بما سبقه.
    """
    # // TODO Abd
    raise NotImplementedError("TODO Abd: validate_solution")
