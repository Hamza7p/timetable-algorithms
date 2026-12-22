"""
الجزء 5: DFS مع التراجع (الخوارزمية الأساسية) + التحقق  —  المسؤول: Zienab
"""


class BacktrackingPart:

    def select_variable(self) -> str:
        """اختيار الجلسة التالية (MRV) | Pick the next session

        الجلسة غير المجدولة ذات أقل عدد من get_candidate_values،
        وعند التساوي الأطول مدة.
        """
        # // TODO Zienab
        raise NotImplementedError("TODO Zienab: select_variable")

    def order_values(self, session_id: str) -> list:
        """ترتيب القيم | Order the candidate values

        ابدأ بالأبكر، ثم يمكن تجربة Least Constraining Value.
        """
        # // TODO Zienab
        raise NotImplementedError("TODO Zienab: order_values")

    def has_dead_end(self) -> bool:
        """التحقق الأمامي | Forward checking

        True إذا بقيت جلسة غير مجدولة بلا أي قيمة ممكنة.
        """
        # // TODO Zienab
        raise NotImplementedError("TODO Zienab: has_dead_end")

    @classmethod
    def validate_solution(cls, problem, placements) -> list:
        """التحقق من الجدول الناتج | Verify a finished timetable

        ابدأ بـ cls.load_problem(problem)، وطبّق الإسنادات واحداً واحداً
        عبر can_place ثم place. أعد قائمة المخالفات (الفارغة = صحيح).
        """
        # // TODO Zienab
        raise NotImplementedError("TODO Zienab: validate_solution")


# ============================================================================
# Recursive Depth-First Search with Backtracking
# ============================================================================

def dfs_recursive(current, visited):
    """البحث بالعمق مع التراجع | Recursive DFS with backtracking

    إذا current في visited: None. أضفها. إذا is_final_state: أعدها.
    لكل child في get_possible_next_states: استدعاء عودي، وأعد أول نتيجة.
    عند فشل الابن: current.meter.backtracks += 1.
    """
    # // TODO Zienab
    raise NotImplementedError("TODO Zienab: dfs_recursive")
