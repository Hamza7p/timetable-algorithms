"""
الجزء 4: الحالات التالية + خوارزمية A*  —  المسؤول: Joulie
"""
import heapq  # ستحتاجها في astar
from itertools import count
from typing import List, Optional

from .models import DAYS, SLOTS_PER_DAY, Placement


class SuccessorsPart:

    def get_candidate_values(self, session_id: str) -> List[Placement]:
        """القيم الممكنة لجلسة | Placements allowed in this state

        كل (يوم، بداية، مكان) يقبله self.can_place.
        """
        # // TODO Joulie
        raise NotImplementedError("TODO Joulie: get_candidate_values")

    def get_possible_next_states(self) -> list:
        """الحالات التالية | Successor states

        لا تتفرع على كل الجلسات (تتكرر الجداول بترتيبات مختلفة):
        session_id = self.select_variable()
        ثم self.place(p) لكل p في self.order_values(session_id).
        أعد [] إذا كان self.has_dead_end().
        """
        # // TODO Joulie
        raise NotImplementedError("TODO Joulie: get_possible_next_states")

    def quick_infeasibility_check(self) -> Optional[str]:
        """كشف الاستحالة قبل البحث | Detect impossibility early

        أعد السبب أو None: جلسة بلا قيم، أو مدرس ساعاته أكثر من توفره،
        أو محاضرات دفعة أكثر من 45 ساعة.
        """
        # // TODO Joulie
        raise NotImplementedError("TODO Joulie: quick_infeasibility_check")

    def heuristic(self) -> int:
        """تقدير الكلفة المتبقية | Estimated remaining cost

        عدد الجلسات غير المجدولة: مقبول لأن كل خطوة تجدول جلسة واحدة.
        """
        # // TODO Joulie
        raise NotImplementedError("TODO Joulie: heuristic")


# ============================================================================
# A*
# ============================================================================

def astar(start, heuristic):
    """خوارزمية A* | A* Search

    ضع في الطابور (g + h, counter, g, state). قارن g (وليس g + h)
    مع best[state] عند السحب، وإلا ستُهمل كل الحالات.
    """
    # // TODO Joulie
    raise NotImplementedError("TODO Joulie: astar")
