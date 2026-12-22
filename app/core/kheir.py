"""
الجزء 3: القيود الصلبة + خوارزمية UCS  —  المسؤول: Kheir

كل دالة قيد تعيد True إذا كان الإسناد الجديد مقبولاً.
"""
import heapq  # ستحتاجها في ucs
from itertools import count

from .models import Placement


class ConstraintsPart:

    def no_student_conflict(self, p: Placement) -> bool:
        """قيد 1: لا تعارض للطلاب | No student conflict

        استخدم self.times_overlap و self.students_overlap.
        """
        # // TODO Kheir
        raise NotImplementedError("TODO Kheir: no_student_conflict")

    def no_resource_conflict(self, p: Placement) -> bool:
        """قيد 2 و3: لا تعارض للمدرس أو المكان | No instructor/room clash"""
        # // TODO Kheir
        raise NotImplementedError("TODO Kheir: no_resource_conflict")

    def room_type_matches(self, p: Placement) -> bool:
        """قيد 4: النظري في المدرج والعملي في المخبر | Room type matches"""
        # // TODO Kheir
        raise NotImplementedError("TODO Kheir: room_type_matches")

    def within_availability(self, p: Placement) -> bool:
        """قيد 5 و6: توفر المدرس والمكان | Instructor and room availability

        استخدم self.fits_availability مرتين.
        """
        # // TODO Kheir
        raise NotImplementedError("TODO Kheir: within_availability")

    def can_place(self, p: Placement) -> bool:
        """كل القيود الصلبة معاً | All hard constraints together

        ارفض الجلسة المجدولة سابقاً، ثم القيود من الأرخص إلى الأغلى.
        """
        # // TODO Kheir
        raise NotImplementedError("TODO Kheir: can_place")


# ============================================================================
# UCS
# ============================================================================

def ucs(start):
    """البحث بالكلفة المنتظمة | Uniform-Cost Search

    frontier = [(0, next(counter), start)] و best = {start: 0}،
    وكلفة كل ابن current_cost + child.cost.
    """
    # // TODO Kheir
    raise NotImplementedError("TODO Kheir: ucs")
