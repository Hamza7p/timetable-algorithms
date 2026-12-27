"""Validate problem input and convert it to model objects."""
import json
import re
from pathlib import Path

from .core.models import (DAYS, SLOTS_PER_DAY, SPECIALIZATIONS, YEARS,
                          Course, Instructor, Problem, Room)

ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,30}$")
LOCALIZATION = json.loads(
    (Path(__file__).resolve().parent / "static" / "localization.json").read_text(encoding="utf-8"))


def _validation_message(error, language):
    params = dict(error["params"])
    if params.get("section"):
        params["section"] = LOCALIZATION[language][params["section"]]
        if language == "en":
            params["section"] = params["section"].lower()
    return LOCALIZATION[language][error["key"]].format(**params)


class ValidationError(Exception):
    def __init__(self, errors):
        super().__init__("; ".join(_validation_message(error, "en") for error in errors))
        self.errors = errors


def _availability(value):
    if value is None:
        return None
    return {d: set(value.get(d, [])) for d in DAYS}


def validate(data):
    """Return keyed validation errors, or an empty list when the input is valid."""
    errors = []

    def err(key, **params):
        errors.append({"key": key, "params": params})

    if not isinstance(data, dict):
        return [{"key": "validation_data_object", "params": {}}]

    ids = {}
    for key in ("rooms", "instructors", "courses"):
        items = data.get(key)
        ids[key] = {}
        if not isinstance(items, list) or not items:
            err("validation_list_empty", section=key)
            continue
        for item in items:
            i = item.get("id") if isinstance(item, dict) else None
            if not isinstance(i, str) or not ID_RE.match(i):
                err("validation_invalid_id", section=key, id=i)
            elif i in ids[key]:
                err("validation_duplicate_id", section=key, id=i)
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
                    err("validation_invalid_availability", id=i)

    for i, r in ids["rooms"].items():
        if r.get("type") not in ("hall", "lab"):
            err("validation_invalid_room_type", id=i)
    for i, t in ids["instructors"].items():
        if t.get("role") not in ("doctor", "engineer"):
            err("validation_invalid_instructor_role", id=i)

    def check_instructor(cid, who):
        if not isinstance(who, str) or who not in ids["instructors"]:
            err("validation_unknown_instructor", course=cid, instructor=who)

    for cid, c in ids["courses"].items():
        if c.get("year") not in YEARS:
            err("validation_invalid_course_year", course=cid)
        specs = c.get("specializations")
        if not isinstance(specs, list) or not specs or any(s not in SPECIALIZATIONS for s in specs):
            err("validation_invalid_specialization", course=cid)
        lec, lab = c.get("lecture"), c.get("lab")
        if not isinstance(lec, dict) or not isinstance(lab, dict):
            err("validation_missing_session_data", course=cid)
            continue
        if lec.get("duration") not in (2, 3):
            err("validation_invalid_lecture_duration", course=cid)
        check_instructor(cid, lec.get("instructor"))
        groups = lab.get("groups")
        if type(groups) is not int or not 0 <= groups <= 10:
            err("validation_invalid_lab_groups", course=cid)
        elif groups:
            if lab.get("duration") not in (2, 3):
                err("validation_invalid_lab_duration", course=cid)
            names = lab.get("instructors")
            if not isinstance(names, list) or not names:
                err("validation_missing_lab_engineer", course=cid)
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
