"""
الجزء 1: نمذجة الجلسات والزمن + خوارزمية BFS  —  المسؤول: Hamza
"""
from collections import deque  # ستحتاجها في bfs
from typing import List

from .models import SLOTS_PER_DAY, Availability, Problem, Session


class ModelingPart:

    @staticmethod
    def build_sessions(problem: Problem) -> List[Session]:
        """توليد الجلسات من المقررات | Expand courses into sessions

        لكل مقرر محاضرة "<course>:L"، ولكل فئة g من 1 إلى lab_groups
        جلسة "<course>:P<g>" مهندسها lab_instructors[(g-1) % العدد].
        """
        # // TODO Hamza
        raise NotImplementedError("TODO Hamza: build_sessions")

    @staticmethod
    def times_overlap(day_a, start_a, dur_a, day_b, start_b, dur_b) -> bool:
        """تقاطع فترتين زمنيتين | Do two time blocks overlap?

        الفترة [start, start+dur)، فالجلسات المتلاصقة لا تتعارض.
        """
        # // TODO Hamza
        raise NotImplementedError("TODO Hamza: times_overlap")

    @staticmethod
    def students_overlap(a: Session, b: Session) -> bool:
        """اشتراك جلستين بالطلاب | Do two sessions share students?

        1) سنة مختلفة أو لا اختصاص مشترك -> لا.   2) إحداهما محاضرة -> نعم.
        3) المقرر نفسه -> نعم للفئة نفسها فقط.
        4) الفئة g من N تغطي [(g-1)/N, g/N)، وتشترك الفئتان إذا تقاطع المجالان.
        """
        # // TODO Hamza
        raise NotImplementedError("TODO Hamza: students_overlap")

    @staticmethod
    def fits_availability(available: Availability, day, start, dur) -> bool:
        """كل ساعات الجلسة متاحة | Is the whole block available?

        None تعني متاح دائماً. ولا تتجاوز الجلسة SLOTS_PER_DAY.
        """
        # // TODO Hamza
        raise NotImplementedError("TODO Hamza: fits_availability")


# ============================================================================
# Breadth-First Search
# ============================================================================

def bfs(start):
    """البحث بالعرض | Breadth-First Search

    queue = deque([start]) و visited = {start}. أعد أول حالة تحقق
    is_final_state، أو None إذا فرغ الطابور.
    """
    # // TODO Hamza
    raise NotImplementedError("TODO Hamza: bfs")
