"""
الجزء 2: الحالة والانتقال + خوارزمية DFS التكرارية  —  المسؤول: Abd
"""
from .models import Placement


class StatePart:

    def is_final_state(self) -> bool:
        """اختبار الهدف | Goal test: every session is assigned"""
        # // TODO Abd
        raise NotImplementedError("TODO Abd: is_final_state")

    def place(self, placement: Placement):
        """الانتقال إلى حالة جديدة | Return a new child state

        لا تعدّل self. انسخ assignments وأضف الإسناد ثم أعد:
        type(self)(self, self.problem, self.sessions, assignments, action)
        حيث action نص يصف الخطوة.
        """
        # // TODO Abd
        raise NotImplementedError("TODO Abd: place")

    def state_key(self):
        """بصمة الحالة للمقارنة | Hashable identity of the state

        لا يهم ترتيب الإسناد: frozenset لقيم assignments.
        """
        # // TODO Abd
        raise NotImplementedError("TODO Abd: state_key")

    def get_path(self) -> list:
        """المسار من الجدول الفارغ | States from the start to this one

        تتبّع parent حتى None ثم اعكس القائمة.
        """
        # // TODO Abd
        raise NotImplementedError("TODO Abd: get_path")


# ============================================================================
# Iterative Depth-First Search
# ============================================================================

def dfs(start):
    """البحث بالعمق التكراري | Iterative Depth-First Search

    stack = [start] و visited = set(). أعد حالة الهدف أو None.
    """
    # // TODO Abd
    raise NotImplementedError("TODO Abd: dfs")
