"""
توصيف المسألة (Problem Description)
===================================
المطلوب: بناء جدول دوام أسبوعي لطلاب السنتين الرابعة والخامسة
(الذكاء الصنعي AI، هندسة البرمجيات SE، هندسة الشبكات NET)
بدءاً من جدول فارغ، مع تحقيق جميع القيود الصلبة.

صياغة المسألة كبحث في فضاء الحالات
----------------------------------
- الحالة الابتدائية : جدول فارغ، وكل الجلسات غير مجدولة.
- الحالة           : جدول جزئي (الجلسات المجدولة + الجلسات المتبقية).
- الانتقال         : اختيار جلسة متبقية ووضعها في (يوم، ساعة بداية، مكان)
                     بشرط ألا تخالف أي قيد صلب.
- حالة الهدف       : لا توجد جلسات متبقية، والجدول صحيح.
- الخوارزمية       : DFS with Backtracking.

هذا الملف مكتمل: يحوي بنى البيانات المشتركة التي يعتمد عليها الفريق.
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple

DAYS: Tuple[str, ...] = ("sun", "mon", "tue", "wed", "thu")
SLOTS_PER_DAY = 9          # من 8:30 حتى 17:30، كل فترة ساعة (0..8)
DAY_START_MINUTES = 8 * 60 + 30
SPECIALIZATIONS = ("AI", "SE", "NET")
YEARS = (4, 5)

# التوفر: {"sun": {0, 1, 2}, ...}  أما None فتعني متاح دائماً
Availability = Optional[Dict[str, Set[int]]]


@dataclass(frozen=True)
class Room:
    id: str
    type: str                      # "hall" مدرج | "lab" مخبر
    available: Availability = None


@dataclass(frozen=True)
class Instructor:
    id: str
    role: str                      # "doctor" | "engineer"
    available: Availability = None # توفر إلزامي (قيد صلب)
    preferred: Availability = None # تفضيل (قيد مرن، لمرحلة لاحقة)


@dataclass(frozen=True)
class Course:
    id: str
    year: int
    specializations: Tuple[str, ...]
    lecture_instructor: str
    lecture_duration: int          # 2 أو 3
    lab_groups: int                # عدد الفئات العملية
    lab_duration: int              # 2 أو 3
    lab_instructors: Tuple[str, ...]


@dataclass(frozen=True)
class Session:
    """وحدة الجدولة: محاضرة نظرية أو جلسة عملية لفئة واحدة."""
    id: str                        # مثال: "ml:L" أو "ml:P2"
    course_id: str
    kind: str                      # "lecture" | "lab"
    year: int
    specializations: Tuple[str, ...]
    instructor_id: str
    duration: int
    group: Optional[int] = None    # رقم الفئة (يبدأ من 1) للعملي فقط
    groups_total: int = 0


@dataclass(frozen=True)
class Placement:
    """إسناد جلسة إلى يوم وساعة بداية ومكان."""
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
class State:
    """الحالة أثناء البحث. تعدَّل في مكانها (apply / undo) لتوفير الذاكرة."""
    sessions: Dict[str, Session]
    assignments: Dict[str, Placement] = field(default_factory=dict)
    unassigned: List[str] = field(default_factory=list)


@dataclass
class SearchStats:
    nodes: int = 0                 # عدد الحالات المولدة
    backtracks: int = 0
    time_ms: float = 0.0
    memory_kb: float = 0.0


@dataclass
class SolveResult:
    status: str                    # "solved" | "infeasible" | "timeout"
    placements: List[Placement] = field(default_factory=list)
    stats: SearchStats = field(default_factory=SearchStats)
