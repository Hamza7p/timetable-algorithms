# دليل مشروع الجدول الجامعي الذكي

**المادة:** خوارزميات البحث الذكية 2026-2027 — كلية الهندسة المعلوماتية، جامعة دمشق
**الفريق:** Hamza · Abd · Kheir · Joulie · Zienab

---

## 1. شرح المسألة

المطلوب برنامج يبدأ من **جدول فارغ** ويبني جدول دوام أسبوعي صحيحاً لطلاب السنتين الرابعة والخامسة، باختصاصات الذكاء الصنعي وهندسة البرمجيات وهندسة الشبكات.

### المعطيات
| البند | القيمة |
|---|---|
| الأيام | الأحد إلى الخميس (5 أيام) |
| الدوام | 8:30 إلى 17:30، أي 9 فترات مدة كل منها ساعة |
| مدة الجلسة | ساعتان أو ثلاث متواصلة |
| المقرر | محاضرة نظرية للدفعة كلها + جلسة عملية لكل فئة |
| الأماكن | مدرجات للنظري، مخابر للعملي، دون قيود سعة |

### القيود الصلبة (لا يجوز خرقها)
1. لا تعارض زمني للطلاب (الدفعة أو الفئة).
2. لا يدرّس الدكتور أو المهندس جلستين في الوقت نفسه.
3. لا يُستخدم المدرج أو المخبر لأكثر من جلسة في الوقت نفسه.
4. النظري في المدرجات والعملي في المخابر.
5. الالتزام بأوقات التواجد الإلزامية للكادر.
6. الالتزام بأوقات توفر المدرجات والمخابر.

### القيود المرنة (لمرحلة لاحقة)
تجميع محاضرات المدرس، تقليل الفجوات وأيام الدوام، تجنب الساعات المتأخرة، توازن الأيام، تفضيلات الكادر. البرنامج **يخزّن** التفضيلات (★ في شبكة التوفر) لكنه لا يطبقها بعد.

---

## 2. تحليل المسألة

### 2.1 صياغتها كبحث في فضاء الحالات
| العنصر | في مسألتنا | في الكود |
|---|---|---|
| الحالة الابتدائية | جدول فارغ، كل الجلسات متبقية | `initial_state` |
| الحالة | جدول جزئي | `State(sessions, assignments, unassigned)` |
| الانتقال | وضع جلسة متبقية في (يوم، بداية، مكان) دون خرق قيد | `apply` بعد `is_consistent` |
| اختبار الهدف | لا جلسات متبقية | `is_goal` |
| التراجع | حذف آخر إسناد | `undo` |

### 2.2 صياغتها كمسألة تلبية قيود (CSP)
- **المتحولات:** الجلسات.
- **المجال:** كل ثلاثية (يوم، ساعة بداية، مكان) ممكنة للجلسة.
- **القيود:** القيود الصلبة الستة.

هذه الصياغة هي التي تسمح بتقنيات التقليم: MRV و Forward Checking.

### 2.3 حجم فضاء البحث
لكل جلسة حتى نحو 100 قيمة (5 أيام × 7 أو 8 بدايات × 2 أو 3 أماكن). الحالة الصعبة فيها 30 جلسة، فالحد الأعلى بحدود 100³⁰ = 10⁶⁰. لذلك لا يمكن تجريب كل الاحتمالات، والتقليم ضروري.

### 2.4 لماذا DFS مع التراجع؟
- عمق الشجرة معروف ومحدود، ويساوي عدد الجلسات.
- كل الحلول على العمق نفسه، فلا فائدة من BFS.
- BFS يخزن مستويات كاملة من الجداول الجزئية، فتنفجر الذاكرة.
- يكفي DFS الاحتفاظ **بالمسار الحالي** فقط، ونعدّل الحالة في مكانها.
- لا نحتاج تخزين الحالات المزارة: إذا اخترنا الجلسة التالية بقاعدة واحدة وجرّبنا كل قيمة مرة، فلا يتكرر الجدول الجزئي نفسه في فرعين.

### 2.5 أثر التمثيل على الذاكرة
| التمثيل | الذاكرة |
|---|---|
| نسخ الجدول كاملاً في كل عقدة | O(n²) على المسار |
| تعديل الحالة بـ `apply` / `undo` | O(n) للإسنادات |
| نسخ المجالات عند Forward Checking | O(n² × d) في أسوأ حالة، وهي الكلفة الأكبر |

حيث n عدد الجلسات و d حجم المجال. Forward Checking يدفع ذاكرة وزمناً أكثر في كل عقدة مقابل عقد أقل بكثير. **قيسوا الفرق في تقريركم** بتشغيل الحالات مع التقليم وبدونه.

---

## 3. البنية الخوارزمية

### 3.1 الملفات
```
timetable/
├── run.py                 تشغيل الخادم
├── app/
│   ├── core/
│   │   ├── models.py      بنى البيانات (مكتمل)
│   │   ├── sessions.py    Hamza
│   │   ├── state.py       Abd
│   │   ├── constraints.py Kheir
│   │   ├── domain.py      Joulie
│   │   └── search.py      Zienab
│   ├── schema.py          التحقق من المدخلات (مكتمل)
│   ├── storage.py         الأرشفة في SQLite (مكتمل)
│   ├── progress.py        متابعة مهام TODO (مكتمل)
│   ├── server.py          الخادم (مكتمل)
│   └── static/            الواجهة وتصدير PDF (مكتملة)
├── data/testcases/        حالات الاختبار
└── tests/test_solver.py
```

### 3.2 بنى البيانات (اقرؤوها جميعاً قبل البدء)
| البنية | أهم الحقول |
|---|---|
| `Problem` | قواميس `rooms` و `instructors` و `courses` ومفتاحها المعرّف |
| `Session` | `id, course_id, kind, year, specializations, instructor_id, duration, group, groups_total` |
| `Placement` | `session_id, day, start, room_id` |
| `State` | `sessions` (قاموس) · `assignments` (معرّف ← Placement) · `unassigned` (قائمة) |
| `SearchStats` | `nodes, backtracks, time_ms, memory_kb` |
| `SolveResult` | `status, placements, stats` |

**اصطلاحات ثابتة**
- اليوم نص: `"sun" "mon" "tue" "wed" "thu"`.
- `start` رقم من 0 إلى 8، حيث 0 = 8:30 و 8 = 16:30.
- التوفر قاموس `{"sun": {0,1,2}}`، والقيمة `None` تعني متاح دائماً.
- `kind` إما `"lecture"` أو `"lab"`، ونوع المكان `"hall"` أو `"lab"`.

### 3.3 مخطط الخوارزمية
```
solve(problem)
 ├─ sessions ← build_sessions(problem)
 ├─ state    ← initial_state(sessions)
 ├─ domains  ← { s.id: generate_domain(problem, s) }
 ├─ إذا quick_infeasibility_check ≠ None → "infeasible"
 └─ backtrack(state, domains)
      ├─ إذا is_goal → True
      ├─ إذا انتهى الوقت → None
      ├─ var ← select_variable(state, domains)
      ├─ لكل p في order_values(state, var, domains):
      │     nodes += 1
      │     إذا is_consistent(p):
      │         apply(state, p)
      │         new ← forward_check(problem, state, domains)
      │         إذا new ≠ None:
      │             r ← backtrack(state, new)
      │             إذا r ≠ False → أعد r
      │         undo(state, var);  backtracks += 1
      └─ أعد False
```

---

## 4. أقسام الفريق

**قواعد عامة للجميع**
- ابحث في ملفك عن `// TODO <اسمك>`.
- لا تغيّر تواقيع الدوال، فزملاؤك يعتمدون عليها.
- احذف سطر `raise NotImplementedError` بعد كتابة الدالة.
- ملفات الاختبار التجريبية أدناه احفظها داخل مجلد `timetable` وشغّلها بـ `python اسم_الملف.py`. إذا لم يظهر أي خطأ فالدوال سليمة في هذه الأمثلة.

---

## Hamza

**ملفك:** `app/core/sessions.py` — الأساس الذي يبني عليه الجميع، فابدأ أولاً.

### 1) `build_sessions(problem) -> List[Session]`
لكل مقرر في `problem.courses.values()`:
- أنشئ محاضرة بالمعرف `"<course>:L"`، ومدرسها `lecture_instructor` ومدتها `lecture_duration`.
- أنشئ لكل فئة `g` من 1 إلى `lab_groups` جلسة `"<course>:P<g>"`.
- مهندسها `lab_instructors[(g - 1) % len(lab_instructors)]`.
- املأ `group = g` و `groups_total = lab_groups`.
- إذا كان `lab_groups = 0` فلا توجد جلسات عملية.

### 2) `times_overlap`
الفترة `[start, start+dur)`. تتقاطع فترتان إذا كان اليوم نفسه، وبدأت كل منهما **قبل** نهاية الأخرى.
- `("sun",0,2)` و `("sun",2,2)` ← لا (متلاصقتان).
- `("sun",0,3)` و `("sun",2,2)` ← نعم.

### 3) `students_overlap(a, b)`
طبّق القواعد بالترتيب:
1. سنة مختلفة، أو لا اختصاص مشترك ← `False`.
2. إحداهما محاضرة ← `True`.
3. المقرر نفسه ← `True` فقط إذا كانت الفئة نفسها.
4. مقرران مختلفان ← الفئة `g` من `N` تمثل المجال `[(g-1)/N, g/N)`. استخدم القاعدة نفسها في تقاطع الفترات. للابتعاد عن أخطاء الكسور اضرب الطرفين بـ `Na × Nb` فتبقى الأعداد صحيحة.

مثال: الفئة 1 من 2 تتقاطع مع 1 و 2 من 3، ولا تتقاطع مع 3 من 3.

### 4) `fits_availability(available, day, start, dur)`
- يجب أن تكون `start >= 0` و `start + dur <= SLOTS_PER_DAY` (استورده من `models`).
- إذا كان `available is None` فالنتيجة `True`.
- وإلا يجب أن تكون **كل** الساعات من `start` إلى `start+dur-1` ضمن `available.get(day, set())`.

### اختبارك (`try_hamza.py`)
```python
from app.core.sessions import times_overlap, students_overlap, fits_availability
from app.core.models import Session

def lab(course, g, n):
    return Session(f"{course}:P{g}", course, "lab", 4, ("AI",), "x", 2, g, n)

assert not times_overlap("sun", 0, 2, "sun", 2, 2)
assert times_overlap("sun", 0, 3, "sun", 2, 2)
assert students_overlap(lab("a", 1, 2), lab("b", 2, 3))
assert not students_overlap(lab("a", 1, 2), lab("b", 3, 3))
assert not students_overlap(lab("a", 1, 2), lab("a", 2, 2))
assert fits_availability(None, "sun", 7, 2)
assert not fits_availability(None, "sun", 8, 2)
assert not fits_availability({"sun": {0, 1}}, "sun", 1, 2)
```

**في التقرير:** توصيف المسألة، وتمثيل الجلسات، وافتراض تقاطع الفئات.

---

## Abd

**ملفك:** `app/core/state.py` — تمثيل فضاء الحالات.

### 1) `initial_state(sessions)`
أعد `State` فيه: `sessions` قاموس من المعرف إلى الجلسة، و `assignments` فارغ، و `unassigned` قائمة كل المعرفات.

### 2) `apply(state, placement)`
أضف الإسناد إلى `assignments` واحذف المعرف من `unassigned`. **عدّل الحالة نفسها** ولا تعد نسخة.

### 3) `undo(state, session_id)`
العملية المعاكسة تماماً: احذفه من `assignments` وأعده إلى `unassigned`.

### 4) `is_goal(state)`
صحيح إذا كانت `unassigned` فارغة.

### 5) `validate_solution(problem, sessions, placements) -> List[str]`
تحقق مستقل من الناتج:
1. ابدأ بحالة ابتدائية جديدة.
2. لكل إسناد: إذا كانت الجلسة مكررة، أو `constraints.is_consistent` أعاد `False`، فأضف رسالة مخالفة. وإلا `apply`.
3. في النهاية أضف رسالة لكل جلسة بقيت في `unassigned`.
4. أعد القائمة، والقائمة الفارغة تعني جدولاً صحيحاً.

> تحتاج دالة Kheir، فاستوردها داخل الدالة: `from .constraints import is_consistent`.

### اختبارك (`try_abd.py`) — لا يحتاج عمل غيرك
```python
from app.core.state import initial_state, apply, undo, is_goal
from app.core.models import Session, Placement

s = Session("ml:L", "ml", "lecture", 4, ("AI",), "rana", 2)
state = initial_state([s])
assert state.unassigned == ["ml:L"] and not is_goal(state)
apply(state, Placement("ml:L", "sun", 0, "H1"))
assert is_goal(state) and "ml:L" in state.assignments
undo(state, "ml:L")
assert state.unassigned == ["ml:L"] and not state.assignments
```

**في التقرير:** تمثيل الحالة، والفرق بين التعديل في المكان ونسخ الجدول.

---

## Kheir

**ملفك:** `app/core/constraints.py` — كل دالة تعيد `True` إذا كان الإسناد **مقبولاً**.

الإسناد الجديد `p` لم يُطبَّق بعد. جلسته هي `state.sessions[p.session_id]`، وتقارنها مع كل إسناد في `state.assignments.values()`.

### 1) `no_student_conflict`
ارفض إذا وُجد إسناد يتقاطع معها زمنياً (`times_overlap`) **و** يشترك معها بالطلاب (`students_overlap`).

### 2) `no_instructor_or_room_conflict`
ارفض إذا وُجد إسناد متقاطع زمنياً له المدرس نفسه **أو** المكان نفسه.

### 3) `room_type_matches`
المحاضرة تحتاج `"hall"`، والعملي يحتاج `"lab"`. المكان هو `problem.rooms[p.room_id]`.

### 4) `within_availability`
استدعِ `fits_availability` مرتين: لتوفر المدرس ولتوفر المكان. يجب أن تنجحا معاً.

### 5) `is_consistent`
اربط الأربع بـ `and` بالترتيب من الأرخص: نوع المكان، ثم التوفر، ثم المدرس والمكان، ثم الطلاب.

### اختبارك (`try_kheir.py`) — يحتاج دوال Hamza
```python
from app import schema
from app.core import constraints as c
from app.core.models import Session, Placement, State
from app.server import load_cases

problem = schema.load_problem(load_cases()[0]["data"])
a = Session("ml:L", "ml", "lecture", 4, ("AI",), "rana", 2)
b = Session("kr:L", "kr", "lecture", 4, ("AI",), "samer", 2)
state = State({a.id: a, b.id: b}, {a.id: Placement(a.id, "sun", 0, "H1")}, [b.id])

assert not c.no_student_conflict(state, Placement(b.id, "sun", 1, "H1"))
assert c.is_consistent(problem, state, Placement(b.id, "sun", 2, "H1"))
assert not c.room_type_matches(problem, state, Placement(b.id, "mon", 0, "L1"))
```

**في التقرير:** نمذجة كل قيد صلب، وأي الدوال تغطي أي قيد (1 إلى 6).

---

## Joulie

**ملفك:** `app/core/domain.py` — التقليم، وهو ما يحدد سرعة البرنامج.

### 1) `generate_domain(problem, session)`
مرّ على كل يوم، وكل `start`، وكل مكان. احتفظ بالإسناد إذا حقق `room_type_matches` و `within_availability`. هاتان تحتاجان حالة، فمرّر `State({session.id: session})`.

### 2) `quick_infeasibility_check(problem, sessions, domains)`
أعد نص السبب عند أول حالة، وإلا `None`:
- جلسة مجالها فارغ.
- مدرس مجموع ساعات جلساته أكبر من ساعات توفره (تجاهل من توفره `None`).
- دفعة مجموع ساعات محاضراتها أكبر من 45.

> لا تجمع ساعات العملي للدفعة كلها، لأن فئات مختلفة قد تتزامن.

### 3) `forward_check(problem, state, domains)`
- أنشئ قاموساً **جديداً**.
- لكل جلسة في `state.unassigned` أبقِ فقط القيم التي تحقق `is_consistent`.
- إذا فرغ مجال أي جلسة أعد `None` فوراً.
- لا تعدّل `domains` الأصلية، لأن Zienab تحتاجها بعد التراجع.

### 4) `order_values(state, session_id, domains)`
أعد **قائمة مرتبة**. ابدأ بالأبكر (`key=start`)، ثم جرّب تحسينها بـ Least Constraining Value وقارن النتائج.

### اختبارك (`try_joulie.py`) — يحتاج دوال Hamza و Kheir
```python
from app import schema
from app.core import domain, sessions
from app.server import load_cases

cases = {c["id"]: c for c in load_cases()}
p = schema.load_problem(cases["easy"]["data"])
s = sessions.build_sessions(p)[0]
values = domain.generate_domain(p, s)
assert len(values) == 40          # 5 أيام × 8 بدايات × مدرج واحد

p = schema.load_problem(cases["no_lab"]["data"])
ss = sessions.build_sessions(p)
doms = {x.id: domain.generate_domain(p, x) for x in ss}
assert domain.quick_infeasibility_check(p, ss, doms) is not None
```

**في التقرير:** عدد العقد مع `forward_check` وبدونه.

---

## Zienab

**ملفك:** `app/core/search.py` — تجمعين عمل الفريق كله.

### 1) `select_variable(state, domains)`
**MRV:** الجلسة ذات أصغر مجال من `state.unassigned`. عند التساوي اختاري الأطول مدة أو الأكثر تعارضاً (Degree).

### 2) `backtrack(problem, state, domains, stats, deadline)`
اتبعي المخطط في القسم 3.3. القيم المعادة ثلاث:
| القيمة | المعنى |
|---|---|
| `True` | وُجد حل. **لا** تتراجعي، فالإسنادات هي الحل |
| `False` | الفرع فاشل، جرّبي غيره |
| `None` | انتهى الوقت، أعيديها للأعلى فوراً |

افحصي الوقت بـ `time.perf_counter() > deadline`. وانتبهي: `if not result` تخلط بين `False` و `None`، فاستخدمي `is False`.

### 3) `solve(problem, time_limit)`
نفّذي الخطوات بالترتيب، ثم:
- `True` ← `SolveResult("solved", list(state.assignments.values()), stats)`
- `False` ← `"infeasible"`
- `None` ← `"timeout"`

### 4) `measure(problem, time_limit)`
ابدئي `tracemalloc.start()` و `time.perf_counter()`، ثم استدعي `solve`، ثم املئي `stats.time_ms` و `stats.memory_kb` (ذروة الذاكرة ÷ 1024). ضعي `tracemalloc.stop()` داخل `finally`.

> الخادم يستدعي `measure` وليس `solve`، فلن يظهر أي جدول قبل كتابتها.

### اختبارك
```
python -m unittest discover -s tests -v
```

**في التقرير:** سبب اختيار DFS مع التراجع، وجدول الأداء لكل حالة (الزمن، الذاكرة، العقد، التراجعات).

---

## 5. الـ Flow الكامل وتكامل الأقسام

### 5.1 من الضغط على الزر إلى الجدول
```mermaid
flowchart TD
    UI["الواجهة: توليد الجدول"] --> API["server.py: POST /api/solve"]
    API --> V{"schema.py: المدخلات صحيحة؟"}
    V -- لا --> E["رفض مع رسائل الخطأ"]
    V -- نعم --> M["Zienab: measure ثم solve"]
    M --> S["Hamza: build_sessions"]
    S --> I["Abd: initial_state"]
    I --> D["Joulie: generate_domain"]
    D --> Q{"Joulie: مستحيلة مبكراً؟"}
    Q -- نعم --> X["infeasible"]
    Q -- لا --> B["Zienab: backtrack"]
    B --> K["Kheir: is_consistent"]
    K --> A["Abd: apply / undo"]
    A --> F["Joulie: forward_check"]
    F --> B
    B --> R["SolveResult"]
    X --> R
    R --> C["Abd: validate_solution (عند وجود حل)"]
    C --> DB["storage.py: أرشفة"]
    E --> DB
    R --> DB
    DB --> OUT["عرض الجدول، CSV، PDF"]
```

### 5.2 من يستدعي من؟
| صاحب الدالة | يستخدم عمل | يستخدم عمله |
|---|---|---|
| Hamza | `models.py` فقط | Kheir، Joulie، Zienab |
| Abd | Kheir (في التحقق) | Zienab، الخادم |
| Kheir | Hamza | Joulie، Zienab، Abd |
| Joulie | Kheir | Zienab |
| Zienab | الجميع | الخادم والواجهة |

### 5.3 مثال يتتبع خطوة واحدة
الحالة «تعارض خفي»: محاضرتان للدفعة نفسها، ولا تتاح أي منهما إلا الاثنين 8:30-10:30.
1. `build_sessions` يولّد المحاضرتين وجلسات العملي.
2. مجال كل محاضرة قيمتان (المدرجان في ذلك الوقت)، وهو الأصغر، فيختارها MRV أولاً.
3. `apply` للمحاضرة الأولى.
4. `forward_check` يجد مجال المحاضرة الثانية فارغاً، لأن الطلاب مشغولون، فيعيد `None`.
5. `undo`، ثم تجربة المدرج الثاني، فيفشل أيضاً.
6. تنتهي القيم، فالنتيجة `infeasible`.

### 5.4 خطة الدمج المقترحة
| الخطوة | من | كيف نتأكد |
|---|---|---|
| 1 | Hamza و Abd (بالتوازي) | `try_hamza.py` و `try_abd.py` |
| 2 | Kheir | `try_kheir.py` |
| 3 | Joulie | `try_joulie.py` |
| 4 | Zienab | اختبارات `unittest` |
| 5 | الجميع | تشغيل الحالات السبع من لوحة التحكم |

يعمل كل شخص في **ملفه فقط**، فلا تحدث تعارضات عند الدمج. صفحة «مهام الفريق» تعرض ما اكتمل بعد إعادة تشغيل الخادم. «مكتملة» تعني أن سطر `NotImplementedError` حُذف، لا أن الدالة صحيحة.

### 5.5 إذا فشل شيء
| العرض | الأرجح |
|---|---|
| «بانتظار TODO» | الدالة المذكورة لم تُكتب بعد |
| «خطأ برمجي» | اقرأ التتبع في نافذة الطرفية |
| «مخالفات القيود» | خلل في `constraints.py` أو `sessions.py` |
| حالة لها حل تظهر «لا يوجد حل» | تقليم زائد، أو `undo` ناقص |
| «انتهت المهلة» | راجع `forward_check` و `select_variable` |
