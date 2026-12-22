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
| الحالة الابتدائية | جدول فارغ، كل الجلسات متبقية | `Timetable.load_problem` |
| الحالة | جدول جزئي | كائن `Timetable` |
| الانتقال | وضع جلسة متبقية في (يوم، بداية، مكان) دون خرق قيد | `place` بعد `can_place` |
| اختبار الهدف | لا جلسات متبقية | `is_final_state` |
| التراجع | العودة إلى الحالة الأب | `dfs_recursive` |

### 2.2 صياغتها كمسألة تلبية قيود (CSP)
- **المتحولات:** الجلسات.
- **المجال:** كل ثلاثية (يوم، ساعة بداية، مكان) ممكنة للجلسة.
- **القيود:** القيود الصلبة الستة.

هذه الصياغة هي التي تسمح بتقنيات التقليم: MRV و Forward Checking.

### 2.3 حجم فضاء البحث
لكل جلسة حتى نحو 100 قيمة (5 أيام × 7 أو 8 بدايات × 2 أو 3 أماكن). الحالة الصعبة فيها 30 جلسة، فالحد الأعلى بحدود 100³⁰ = 10⁶⁰. لذلك لا يمكن تجريب كل الاحتمالات، والتقليم ضروري.

### 2.4 لماذا DFS مع التراجع؟
- عمق الشجرة يساوي عدد الجلسات، وكل الحلول على العمق الأخير.
- BFS و UCS و A* تولّد تقريباً كل المستويات قبل بلوغ العمق الأخير، فتنفد المهلة والذاكرة.
- DFS ينزل مباشرة نحو جدول مكتمل، ولا يتراجع إلا عند الفشل.

### 2.5 أثر التمثيل على الذاكرة
على نمط `Batchies`، كل انتقال ينشئ **كائناً جديداً** بنسخة من الإسنادات ومؤشر إلى الأب.
- التراجع بسيط: نترك الابن ونعود إلى الأب.
- الكلفة: O(n) لكل حالة، وتتضاعف لأننا نولّد كل الأبناء دفعة واحدة (O(n² × d) على المسار).
- `visited` يخزّن كل حالة مزارة. ولأننا نتفرّع على **جلسة واحدة** في كل حالة، فلا تتكرر الجداول، ويمكن الاستغناء عنه في DFS. **جرّبوا حذفه وقيسوا الفرق**، فهذا سؤال الوظيفة نفسه.

---

## 3. البنية الخوارزمية

### 3.1 الملفات
```
timetable/
├── main.py                تشغيل الخوارزميات من الطرفية
├── run.py                 تشغيل الواجهة
├── app/core/
│   ├── models.py          بنى البيانات                      (مكتمل)
│   ├── timetable.py       صنف المسألة Timetable            (مكتمل)
│   ├── runner.py          التشغيل وقياس الأداء              (مكتمل)
│   ├── hamza.py           ModelingPart     + bfs
│   ├── abd.py             StatePart        + dfs
│   ├── kheir.py           ConstraintsPart  + ucs
│   ├── joulie.py          SuccessorsPart   + astar
│   └── zienab.py          BacktrackingPart + dfs_recursive
├── app/ (server, schema, storage, static)                   (مكتملة)
├── data/testcases/
└── tests/test_solver.py
```
ملفات الأشخاص **لا يستورد أحدها من الآخر**. كل جزء يصل إلى عمل الآخرين عبر `self`.

### 3.2 المقابلة مع ملف Batchies
| Batchies | Timetable | صاحبها |
|---|---|---|
| `INIT_Grid` / `SOLVE_Grid` | حالات `data/testcases` (الهدف: كل الجلسات مجدولة) | مكتمل |
| `load_board` | `load_problem` | مكتمل، ويستدعي `build_sessions` |
| `is_final_state` | `is_final_state` | Abd |
| `can_press` | `can_place` | Kheir |
| `get_neighbors_values` | `get_candidate_values` | Joulie |
| `press` | `place` | Abd |
| `get_possible_next_states` | `get_possible_next_states` | Joulie |
| `__eq__` / `__hash__` | تعتمد على `state_key` | Abd |
| `print_path` | `print_path`، ويعتمد على `get_path` | مكتمل + Abd |
| `bfs, dfs, ucs, astar, dfs_recursive` | الأسماء نفسها | واحدة لكل شخص |

### 3.3 مخطط الخوارزمية الأساسية
```
runner.solve(problem)
 ├─ start ← Timetable.load_problem(problem)
 ├─ إذا start.quick_infeasibility_check() → "infeasible"
 └─ dfs_recursive(start, visited)
      ├─ إذا current في visited → None
      ├─ إذا current.is_final_state() → current
      ├─ لكل child في current.get_possible_next_states():
      │     ├─ has_dead_end()؟ → لا أبناء
      │     ├─ var ← select_variable()
      │     └─ place(p) لكل p في order_values(var)
      │     result ← dfs_recursive(child)
      │     إذا result ≠ None → أعده
      │     backtracks += 1
      └─ None
```
المهلة وعدّ الحالات يقوم بهما `timetable.py` تلقائياً، فلا تكتبوهما في دوالكم.

### 3.4 اصطلاحات ثابتة
- اليوم: `"sun" "mon" "tue" "wed" "thu"`. و `start` من 0 (8:30) إلى 8 (16:30).
- التوفر `{"sun": {0,1,2}}`، و `None` تعني متاح دائماً.
- `self.sessions` قاموس الجلسات، و `self.assignments` من معرف الجلسة إلى `Placement`، و `self.problem` المعطيات.

---

## 4. أقسام الفريق

**للجميع:** ابحث عن `// TODO <اسمك>`، ولا تغيّر التواقيع، واحذف `raise NotImplementedError` بعد الكتابة. احفظ ملف الاختبار داخل مجلد `timetable`، وشغّله بـ `python اسم_الملف.py`، وعدم ظهور خطأ يعني نجاح الأمثلة.

---

## Hamza — `app/core/hamza.py`
ابدأ أولاً، فـ `load_problem` يعتمد على `build_sessions`.

1. **`build_sessions`**: لكل مقرر محاضرة `"<course>:L"`، ولكل فئة `g` جلسة `"<course>:P<g>"` بمهندس `lab_instructors[(g-1) % len(...)]`، مع `group` و `groups_total`.
2. **`times_overlap`**: اليوم نفسه، وكل فترة تبدأ قبل نهاية الأخرى.
3. **`students_overlap`**: سنة أو اختصاص مختلف ← لا. محاضرة ← نعم. المقرر نفسه ← الفئة نفسها فقط. غير ذلك قارن المجالين `[(g-1)/N, g/N)`، واضرب بـ `Na × Nb` لتبقى الأعداد صحيحة.
4. **`fits_availability`**: داخل الدوام، وكل ساعة ضمن `available.get(day, set())`.
5. **`bfs`**: مثل `bfs` في ملف Batchies تماماً: `deque` و `visited` و `get_possible_next_states`.

```python
from app.core.hamza import ModelingPart as M
assert not M.times_overlap("sun", 0, 2, "sun", 2, 2)
assert M.times_overlap("sun", 0, 3, "sun", 2, 2)
assert M.fits_availability(None, "sun", 7, 2)
assert not M.fits_availability(None, "sun", 8, 2)
```
**في التقرير:** توصيف المسألة، ونتائج BFS.

---

## Abd — `app/core/abd.py`
1. **`is_final_state`**: عدد الإسنادات يساوي عدد الجلسات.
2. **`place`**: انسخ `self.assignments`، وأضف الإسناد، وأنشئ `type(self)(self, self.problem, self.sessions, new, action)`. **لا تعدّل `self`.**
3. **`state_key`**: `frozenset` لقيم الإسنادات.
4. **`get_path`**: تتبّع `parent` ثم اعكس القائمة.
5. **`dfs`**: مثل `dfs` في Batchies: `stack` و `visited`. اعكس ترتيب الأبناء عند الدفع ليُجرَّب الأفضل أولاً.

```python
from app.core.models import Placement
from app.core.timetable import Timetable

start = Timetable(None, None, {"a": None}, {})
child = start.place(Placement("a", "sun", 0, "H1"))
assert not start.is_final_state() and child.is_final_state()
assert not start.assignments and child.parent is start
assert child.get_path() == [start, child]
```
**في التقرير:** تمثيل الحالة، وكلفة النسخ مقابل التعديل في المكان.

---

## Kheir — `app/core/kheir.py`
جلسة الإسناد الجديد `self.sessions[p.session_id]`، وتقارنها مع `self.assignments.values()`.

1. **`no_student_conflict`**: ارفض عند تقاطع الوقت **و** الطلاب.
2. **`no_resource_conflict`**: ارفض عند تقاطع الوقت مع المدرس نفسه **أو** المكان نفسه.
3. **`room_type_matches`**: محاضرة ← `"hall"`، وعملي ← `"lab"`.
4. **`within_availability`**: `self.fits_availability` للمدرس وللمكان.
5. **`can_place`**: غير مجدولة سابقاً، ثم الأربعة بـ `and` من الأرخص.
6. **`ucs`**: مثل `ucs` في Batchies: `heapq` و `best`، والكلفة `g + child.cost`.

```python
# يحتاج دوال Hamza و Abd
from app import schema
from app.core.models import Placement
from app.core.timetable import Timetable
from app.server import load_cases

problem = schema.load_problem(load_cases()[0]["data"])
s = Timetable.load_problem(problem).place(Placement("ml:L", "sun", 0, "H1"))
assert not s.can_place(Placement("kr:L", "sun", 1, "H1"))
assert s.can_place(Placement("kr:L", "sun", 2, "H1"))
assert not s.room_type_matches(Placement("kr:L", "mon", 0, "L1"))
```
**في التقرير:** نمذجة القيود الستة، ونتائج UCS.

---

## Joulie — `app/core/joulie.py`
1. **`get_candidate_values`**: كل (يوم، بداية، مكان) يقبله `self.can_place`.
2. **`get_possible_next_states`**: إذا اكتمل الجدول أو `has_dead_end()` أعد `[]`. وإلا تفرّع على **جلسة واحدة** من `select_variable()`، وطبّق `place` على `order_values`.
3. **`quick_infeasibility_check`**: أعد سبباً إذا وُجدت جلسة بلا قيم، أو مدرس ساعاته أكثر من توفره، أو محاضرات دفعة أكثر من 45 ساعة.
4. **`heuristic`**: عدد `self.unassigned`.
5. **`astar`**: الطابور `(g + h, counter, g, state)`.

> **انتبهي:** في `astar` بملف Batchies تُدفع الأولوية `child_cost + 1` ثم تُقارن مع `best`، فتُهمل كل الأبناء، ويطبع "No solution" رغم أن BFS يحلها بـ 11 خطوة. لهذا نخزّن `g` منفصلاً.

```python
# يحتاج دوال Hamza و Abd و Kheir
from app import schema
from app.core.timetable import Timetable
from app.server import load_cases

s = Timetable.load_problem(schema.load_problem(load_cases()[0]["data"]))
assert len(s.get_candidate_values("ml:L")) == 40   # 5 أيام × 8 بدايات × مدرج
assert s.heuristic() == 6
```
**في التقرير:** أثر `heuristic`، ونتائج A*.

---

## Zienab — `app/core/zienab.py`
1. **`select_variable`** (MRV): أقل عدد من `get_candidate_values`، وعند التساوي الأطول مدة.
2. **`order_values`**: قيم الجلسة مرتبة بالأبكر.
3. **`has_dead_end`**: أي جلسة غير مجدولة بلا قيم.
4. **`validate_solution`**: ابدأ من `cls.load_problem(problem)`، ولكل إسناد: `can_place` ثم `place`، وإلا سجّلي مخالفة. أضيفي الجلسات غير المجدولة.
5. **`dfs_recursive`**: مثل نظيرتها في Batchies، مع `current.meter.backtracks += 1` عند فشل ابن.

الاختبار: `python -m unittest discover -s tests -v`

**في التقرير:** لماذا DFS مع التراجع، وجدول مقارنة الخوارزميات.

---

## 5. الـ Flow الكامل وتكامل الأقسام

### 5.1 من الضغط على الزر إلى الجدول
```mermaid
flowchart TD
    UI["الواجهة أو main.py"] --> V{"schema.py: المدخلات صحيحة؟"}
    V -- لا --> E["رفض مع رسائل الخطأ"]
    V -- نعم --> R["runner.solve"]
    R --> L["load_problem ← Hamza: build_sessions"]
    L --> Q{"Joulie: quick_infeasibility_check"}
    Q -- مستحيلة --> X["infeasible"]
    Q -- ممكنة --> D["Zienab: dfs_recursive"]
    D --> G["Joulie: get_possible_next_states"]
    G --> S["Zienab: has_dead_end / select_variable / order_values"]
    S --> C["Kheir: can_place"]
    C --> P["Abd: place"]
    P --> D
    D --> OUT["SolveResult"]
    X --> OUT
    OUT --> W["Zienab: validate_solution، ثم الأرشفة والعرض و PDF"]
```

### 5.2 الاعتماد بين الأقسام
| صاحب القسم | يحتاج عمل |
|---|---|
| Hamza | لا أحد (`bfs` تحتاج الجميع) |
| Abd | لا أحد (`dfs` تحتاج الجميع) |
| Kheir | Hamza |
| Joulie | Kheir، Abd، Zienab |
| Zienab | Joulie، Kheir، Abd |

### 5.3 خطة الدمج
1. Hamza و Abd بالتوازي (ما عدا خوارزميتيهما).
2. Kheir.
3. Joulie (`get_candidate_values` أولاً) ثم Zienab.
4. تشغيل `unittest`، ثم كتابة كل شخص خوارزميته وتجربتها:
   `python main.py --case easy --algorithm bfs`

### 5.4 ماذا تتوقعون في المقارنة
في تجربتنا بحل مرجعي: DFS بنوعيه حلّ الحالات الثلاث خلال ثوانٍ، أما BFS و UCS و A* فبلغت مهلة 20 ثانية حتى في الحالة السهلة. **هذا متوقع وليس خطأ** ما دامت كلفة الخطوة 1 وكل الحلول على العمق نفسه. قد تختلف أرقامكم بحسب تنفيذكم وأجهزتكم.
