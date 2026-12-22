"""
المرحلة 1: نمذجة الجلسات والزمن  —  المسؤول: Hamza
"""
from typing import List

from .models import Availability, Problem, Session


def build_sessions(problem: Problem) -> List[Session]:
    """توليد قائمة الجلسات من المقررات | Expand courses into sessions

    لكل مقرر:
      - محاضرة واحدة بالمعرف "<course>:L".
      - جلسة عملية لكل فئة g من 1 إلى lab_groups بالمعرف "<course>:P<g>".
      - مهندس الفئة g هو lab_instructors[(g - 1) % len(lab_instructors)].
    """
    # // TODO Hamza
    raise NotImplementedError("TODO Hamza: build_sessions")


def times_overlap(day_a: str, start_a: int, dur_a: int,
                  day_b: str, start_b: int, dur_b: int) -> bool:
    """هل تتقاطع فترتان زمنيتان؟ | Do two time blocks overlap?

    الفترات نصف مفتوحة [start, start + dur)، فالجلسات المتلاصقة لا تتعارض.
    """
    # // TODO Hamza
    raise NotImplementedError("TODO Hamza: times_overlap")


def students_overlap(a: Session, b: Session) -> bool:
    """هل تشترك جلستان بالطلاب؟ | Do two sessions share students?

    القواعد:
      1. سنة مختلفة أو لا اختصاص مشترك  -> لا.
      2. إحداهما محاضرة (للدفعة كلها)   -> نعم.
      3. عمليتان للمقرر نفسه            -> نعم فقط إذا كانت الفئة نفسها.
      4. عمليتان لمقررين مختلفين: الفئة g من N تغطي المجال
         [(g-1)/N , g/N) من الدفعة، وتشترك الفئتان إذا تقاطع المجالان.
    """
    # // TODO Hamza
    raise NotImplementedError("TODO Hamza: students_overlap")


def fits_availability(available: Availability, day: str, start: int, dur: int) -> bool:
    """هل كل ساعات الجلسة ضمن التوفر؟ | Is the whole block available?

    available = None تعني متاح دائماً.
    يجب أيضاً ألا تتجاوز الجلسة نهاية الدوام (SLOTS_PER_DAY).
    """
    # // TODO Hamza
    raise NotImplementedError("TODO Hamza: fits_availability")
