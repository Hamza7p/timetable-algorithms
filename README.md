# الجدول الذكي — وظيفة خوارزميات البحث الذكية 2026-2027

## التشغيل
يحتاج Python 3.9 أو أحدث فقط، دون أي مكتبات خارجية.

    python run.py                              # يفتح http://127.0.0.1:8000
    python -m unittest discover -s tests -v    # حالات الاختبار

## تنزيل PDF
من صفحة «الجدول النهائي» ← «تنزيل PDF»: صفحة A4 أفقية لكل سنة واختصاص.

## البنية
    app/core/models.py       توصيف المسألة وبنى البيانات (مكتمل)
    app/core/sessions.py     الجلسات والزمن              TODO Hamza
    app/core/state.py        فضاء الحالات                TODO Abd
    app/core/constraints.py  القيود الصلبة               TODO Kheir
    app/core/domain.py       المجالات والتقليم           TODO Joulie
    app/core/search.py       DFS مع التراجع والقياس      TODO Zienab
    app/schema.py, storage.py, server.py, static/        البنية والواجهة (مكتملة)
    data/testcases/          حالات الاختبار
    data/samples/            جداول توضيحية لمعاينة الواجهة
    data/archive.db          الأرشيف (يُنشأ تلقائياً)

## توزيع العمل
| الاسم | الدوال | تحليل في التقرير |
|---|---|---|
| Hamza | build_sessions, times_overlap, students_overlap, fits_availability | توصيف المسألة وتمثيل الجلسات |
| Abd | initial_state, apply, undo, is_goal, validate_solution | تمثيل الحالة وأثره على الذاكرة |
| Kheir | no_student_conflict, no_instructor_or_room_conflict, room_type_matches, within_availability, is_consistent | نمذجة القيود الصلبة |
| Joulie | generate_domain, quick_infeasibility_check, forward_check, order_values | أثر التقليم على عدد الحالات |
| Zienab | select_variable, backtrack, solve, measure | لماذا DFS مع التراجع، ونتائج الأداء |

الأعباء متقاربة: عدد الدوال 4 أو 5، ودوال Abd والقيود قصيرة.

## ترتيب العمل المقترح
Hamza ← Abd ← Kheir ← Joulie ← Zienab. يمكن العمل بالتوازي لأن تواقيع الدوال ثابتة.
كل تعليق بالشكل `# // TODO Name` (لأن `//` وحدها ليست تعليقاً في Python).
احذف سطر `raise NotImplementedError` بعد كتابة الدالة، فتتحدث صفحة «مهام الفريق».

## افتراضات اعتُمدت (راجعوها مع المدرّس)
1. «متاح / تستطيع» قيد صلب، و«يفضّل» قيد مرن يُخزَّن ولا يُطبَّق في هذه المرحلة.
2. الفترة الصباحية للدكتور خالد من 8:30 حتى 12:30.
3. فئتا عملي لمقررين مختلفين تشتركان بالطلاب إذا تقاطعت حصتاهما من الدفعة
   (مثلاً الفئة 1 من 2 تتقاطع مع الفئتين 1 و2 من 3).
4. توفر القاعات يُدخل يدوياً لتمثيل انشغالها بالسنوات الأخرى.
5. أسماء المقررات والمدرسين في حالات الاختبار (عدا باسل وخالد وعمر ونور) افتراضية.

## حالات الاختبار
| الحالة | المتوقع |
|---|---|
| سهلة، متوسطة، صعبة | يوجد حل |
| عبء يتجاوز التوفر، لا مخبر متاح، تعارض خفي | لا يوجد حل |
| مدخلات خاطئة | مرفوضة قبل البحث |
