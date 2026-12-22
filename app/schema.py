"""التحقق من مدخلات المسألة وتحويلها إلى كائنات (مكتمل)."""
import re

from .core.models import (DAYS, SLOTS_PER_DAY, SPECIALIZATIONS, YEARS,
                          Course, Instructor, Problem, Room)

ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,30}$")


class ValidationError(Exception):
    def __init__(self, errors):
        super().__init__("; ".join(e["en"] for e in errors))
        self.errors = errors


def _availability(value):
    if value is None:
        return None
    return {d: set(value.get(d, [])) for d in DAYS}


def validate(data):
    """يعيد قائمة أخطاء ثنائية اللغة (فارغة = المدخلات صحيحة)."""
    errors = []

    def err(ar, en):
        errors.append({"ar": ar, "en": en})

    if not isinstance(data, dict):
        return [{"ar": "البيانات ليست كائناً", "en": "Data is not an object"}]

    ids = {}
    for key, ar in (("rooms", "الأماكن"), ("instructors", "المدرسين"), ("courses", "المقررات")):
        items = data.get(key)
        ids[key] = {}
        if not isinstance(items, list) or not items:
            err(f"قائمة {ar} فارغة", f"The {key} list is empty")
            continue
        for item in items:
            i = item.get("id") if isinstance(item, dict) else None
            if not isinstance(i, str) or not ID_RE.match(i):
                err(f"معرّف غير صالح في {ar}: {i}", f"Invalid id in {key}: {i}")
            elif i in ids[key]:
                err(f"معرّف مكرر في {ar}: {i}", f"Duplicate id in {key}: {i}")
            else:
                ids[key][i] = item

    for key in ("rooms", "instructors"):
        for i, item in ids[key].items():
            for field in ("available", "preferred"):
                av = item.get(field)
                if av is None:
                    continue
                ok = isinstance(av, dict) and all(
                    d in DAYS and isinstance(s, list)
                    and all(type(x) is int and 0 <= x < SLOTS_PER_DAY for x in s)
                    for d, s in av.items())
                if not ok:
                    err(f"توفر غير صالح: {i}", f"Invalid availability: {i}")

    for i, r in ids["rooms"].items():
        if r.get("type") not in ("hall", "lab"):
            err(f"نوع المكان {i} يجب أن يكون مدرجاً أو مخبراً", f"Room {i} type must be hall or lab")
    for i, t in ids["instructors"].items():
        if t.get("role") not in ("doctor", "engineer"):
            err(f"صفة المدرس {i} غير صالحة", f"Instructor {i} has an invalid role")

    def check_instructor(cid, who):
        if not isinstance(who, str) or who not in ids["instructors"]:
            err(f"المقرر {cid}: مدرس غير معروف ({who})", f"Course {cid}: unknown instructor ({who})")

    for cid, c in ids["courses"].items():
        if c.get("year") not in YEARS:
            err(f"المقرر {cid}: السنة يجب أن تكون 4 أو 5", f"Course {cid}: year must be 4 or 5")
        specs = c.get("specializations")
        if not isinstance(specs, list) or not specs or any(s not in SPECIALIZATIONS for s in specs):
            err(f"المقرر {cid}: اختصاص غير صالح", f"Course {cid}: invalid specialization")
        lec, lab = c.get("lecture"), c.get("lab")
        if not isinstance(lec, dict) or not isinstance(lab, dict):
            err(f"المقرر {cid}: بيانات النظري أو العملي ناقصة", f"Course {cid}: lecture/lab data missing")
            continue
        if lec.get("duration") not in (2, 3):
            err(f"المقرر {cid}: مدة المحاضرة ساعتان أو ثلاث", f"Course {cid}: lecture must be 2 or 3 hours")
        check_instructor(cid, lec.get("instructor"))
        groups = lab.get("groups")
        if type(groups) is not int or not 0 <= groups <= 10:
            err(f"المقرر {cid}: عدد الفئات بين 0 و10", f"Course {cid}: groups must be 0-10")
        elif groups:
            if lab.get("duration") not in (2, 3):
                err(f"المقرر {cid}: مدة العملي ساعتان أو ثلاث", f"Course {cid}: lab must be 2 or 3 hours")
            names = lab.get("instructors")
            if not isinstance(names, list) or not names:
                err(f"المقرر {cid}: حدد مهندس العملي", f"Course {cid}: choose a lab engineer")
            else:
                for who in names:
                    check_instructor(cid, who)
    return errors


def load_problem(data):
    errors = validate(data)
    if errors:
        raise ValidationError(errors)
    return Problem(
        rooms={r["id"]: Room(r["id"], r["type"], _availability(r.get("available")))
               for r in data["rooms"]},
        instructors={t["id"]: Instructor(t["id"], t["role"], _availability(t.get("available")),
                                         _availability(t.get("preferred")))
                     for t in data["instructors"]},
        courses={c["id"]: Course(
            c["id"], c["year"], tuple(c["specializations"]),
            c["lecture"]["instructor"], c["lecture"]["duration"],
            c["lab"]["groups"], c["lab"].get("duration", 2),
            tuple(c["lab"].get("instructors", []))) for c in data["courses"]},
    )
