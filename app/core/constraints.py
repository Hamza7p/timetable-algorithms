"""
المرحلة 3: القيود الصلبة (Hard Constraints)  —  المسؤول: Kheir

كل دالة تعيد True إذا كان الإسناد الجديد لا يخالف القيد.
"""
from .models import Placement, Problem, State


def no_student_conflict(state: State, p: Placement) -> bool:
    """قيد 1: لا تعارض للطلاب | No student conflict

    استخدم sessions.students_overlap و sessions.times_overlap.
    """
    # // TODO Kheir
    raise NotImplementedError("TODO Kheir: no_student_conflict")


def no_instructor_or_room_conflict(state: State, p: Placement) -> bool:
    """قيد 2 و3: لا تعارض للمدرس أو المكان | No instructor/room clash"""
    # // TODO Kheir
    raise NotImplementedError("TODO Kheir: no_instructor_or_room_conflict")


def room_type_matches(problem: Problem, state: State, p: Placement) -> bool:
    """قيد 4: النظري في المدرج والعملي في المخبر | Room type matches"""
    # // TODO Kheir
    raise NotImplementedError("TODO Kheir: room_type_matches")


def within_availability(problem: Problem, state: State, p: Placement) -> bool:
    """قيد 5 و6: توفر المدرس والمكان | Instructor and room availability

    استخدم sessions.fits_availability للمدرس وللمكان.
    """
    # // TODO Kheir
    raise NotImplementedError("TODO Kheir: within_availability")


def is_consistent(problem: Problem, state: State, p: Placement) -> bool:
    """جمع كل القيود الصلبة | All hard constraints together

    ابدأ بالأرخص حساباً ثم الأغلى، وتوقف عند أول مخالفة.
    """
    # // TODO Kheir
    raise NotImplementedError("TODO Kheir: is_consistent")
