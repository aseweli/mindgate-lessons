#!/usr/bin/env python3
"""Start a course, unit, lesson or exam for MindGate with the files already in the right place.

Run it from this folder (the lessons repository). Anything you leave out is asked for.

  python3 tools/new.py course ece2372 --code "ECE 2372" --title "Digital Logic Design" --term "Spring 2027" --icon circuit
  python3 tools/new.py unit ece2372 u1 --title "Number systems and codes" --from 2027-01-20 --to 2027-02-03
  python3 tools/new.py lesson ece2372 ece-1.1-number-systems --title "Number systems" --section 1.1
  python3 tools/new.py exam ece2372 exam1 --title "Exam 1" --at 2027-02-24 --after-unit u2

A new lesson is a working skeleton (Learn, Examples, Practice and Exam review tabs, and one sample problem) that already
passes the checker. The parts to write are marked TODO, and the checker lists any TODO you leave behind.
Uses only the Python standard library.
"""
import argparse
import datetime
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,79}$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2})?$")
ICONS = {"math": "#58a6ff", "chem": "#f85149", "physics": "#3fb950", "code": "#a371f7", "circuit": "#e3b341", "book": "#8b949e"}


class Stop(Exception):
    pass


def read(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def write_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def ask(value, prompt, default=None, check=None, required=True):
    """The option's value, or (when it was left out and this is a terminal) ask for it."""
    if isinstance(value, str) and not value.strip():
        value = None                     # --title "" is the same as leaving it out
    while value is None:
        if not sys.stdin.isatty():
            if default is not None or not required:
                return default
            raise Stop("%s is missing. Give it on the command line, or run this in a terminal to be asked" % prompt.split(" (")[0])
        shown = " [%s]" % default if default else ""
        value = input("%s%s: " % (prompt, shown)).strip() or default
        if value is None and not required:
            return None
    if check:
        err = check(value)
        if err:
            raise Stop(err)
    return value


def ident(kind):
    return lambda v: None if ID.match(v) else "%s id %r: use letters, digits, - _ . only (at most 80)" % (kind, v)


def date(v):
    if v is None:
        return None
    if DATE.match(v):
        try:
            datetime.datetime.fromisoformat(v)
            return None
        except ValueError:
            return "%r is not a real date" % v
    return "dates look like 2027-01-20 (or 2027-01-20T19:00): got %r" % v


def course_path(cid):
    p = os.path.join(ROOT, "courses", cid, "course.json")
    if not os.path.exists(p):
        raise Stop("there's no course %r yet. Start it with: python3 tools/new.py course %s" % (cid, cid))
    return p


# ------------------------------------------------------------------------------------------------ course
def new_course(a):
    cid = ask(a.id, "Course id (folder name, e.g. ece2372)", check=ident("course"))
    folder = os.path.join(ROOT, "courses", cid)
    if os.path.exists(folder):
        raise Stop("courses/%s already exists" % cid)
    code = ask(a.code, "Code (e.g. ECE 2372)")
    title = ask(a.title, "Title")
    term = ask(a.term, "Term (e.g. Spring 2027)", required=False)
    icon = ask(a.icon, "Icon (%s)" % ", ".join(ICONS), default="book",
               check=lambda v: None if v in ICONS else "icon must be one of: " + ", ".join(ICONS))
    course = {"id": cid, "code": code, "title": title}
    if term:
        course["term"] = term
    course.update({"accent": ICONS[icon], "icon": icon,
                   "rules": {"calculator": True, "exact_answers": False, "notes": "TODO: exam rules from the syllabus."},
                   "notes": "TODO: grading, policies and key dates from the syllabus (Markdown).",
                   "units": [], "exams": [], "resources": []})
    write(os.path.join(folder, "course.json"), course)
    os.makedirs(os.path.join(folder, "lessons"), exist_ok=True)
    idx_path = os.path.join(ROOT, "mindgate.json")
    idx = read(idx_path) if os.path.exists(idx_path) else {"schema": 1, "courses": []}
    if cid not in idx.setdefault("courses", []):
        idx["courses"].append(cid)
        write(idx_path, idx)
    print("Made courses/%s/course.json and added %s to mindgate.json." % (cid, cid))
    print("Next: python3 tools/new.py unit %s u1 --title \"...\"" % cid)


# ------------------------------------------------------------------------------------------------ unit
def new_unit(a):
    cid = ask(a.course, "Course id", check=ident("course"))
    path = course_path(cid)
    c = read(path)
    uid = ask(a.id, "Unit id (e.g. u1, ch03)", check=ident("unit"))
    if any(u.get("id") == uid for u in c.get("units", [])):
        raise Stop("%s already has a unit %r" % (cid, uid))
    unit = {"id": uid, "title": ask(a.title, "Title")}
    for key, v in (("from", a.start), ("to", a.end)):
        err = date(v)
        if err:
            raise Stop(err)
        if v:
            unit[key] = v
    if unit.get("from") and unit.get("to") and unit["from"] > unit["to"]:
        raise Stop("the unit ends (%s) before it starts (%s)" % (unit["to"], unit["from"]))
    unit["lessons"] = []
    c.setdefault("units", []).append(unit)
    write(path, c)
    print("Added unit %s to %s." % (uid, cid))
    return uid


# ------------------------------------------------------------------------------------------------ lesson
def short_label(title, limit=28):
    """The sidebar label: the title, or as many whole words as fit, without a dangling "and"/"of"."""
    if len(title) <= limit:
        return title
    words, out = title.split(), []
    for w in words:
        if len(" ".join(out + [w])) > limit:
            break
        out.append(w)
    while len(out) > 1 and out[-1].lower().strip(",;:") in {"and", "or", "of", "the", "to", "for", "with", "in", "on", "a", "an", "&"}:
        out.pop()
    return " ".join(out).rstrip(",;:") or title[:limit]


LEARN_MD = """TODO: one short paragraph on why this matters (where it shows up later, and on the exam).

## The idea

TODO: build it up from a simple case to exam level, with small examples. Use $...$ for math.
"""

PROBLEM_MD = """TODO: replace this sample with a real problem. Random numbers come from "vars" in the .json file.

What is $[$a] \\times [$b]$?

[_____]{answer}

## Solution

$[$a] \\times [$b] = [$p]$.
"""


def new_lesson(a):
    cid = ask(a.course, "Course id", check=ident("course"))
    path = course_path(cid)
    c = read(path)
    lid = ask(a.id, "Lesson id (e.g. ece-1.1-number-systems)", check=ident("lesson"))
    folder = os.path.join(ROOT, "courses", cid, "lessons", lid)
    if os.path.exists(folder):
        raise Stop("courses/%s/lessons/%s already exists" % (cid, lid))
    if any(lid in u.get("lessons", []) for u in c.get("units", [])):
        raise Stop("%s already lists a lesson %r" % (cid, lid))
    title = ask(a.title, "Title")
    if not 1 <= a.minutes <= 600:
        raise Stop("--minutes should be from 1 to 600: got %d" % a.minutes)
    units = c.setdefault("units", [])
    uid = a.unit or (units[-1]["id"] if units else None)
    if not units and not a.unit:
        units.append({"id": "u1", "title": "TODO: unit title", "lessons": []})
        uid = "u1"
    unit = next((u for u in units if u.get("id") == uid), None)
    if unit is None:
        raise Stop("%s has no unit %r. Add it first: python3 tools/new.py unit %s %s --title \"...\"" % (cid, uid, cid, uid))

    lesson = {"id": lid, "title": title, "short": short_label(title)}
    if a.section:
        lesson["section"] = a.section
    lesson.update({
        "minutes": a.minutes, "difficulty": 2,
        "objective": "TODO: one sentence on what the student can do after this lesson.",
        "tabs": [
            {"id": "learn", "title": "Learn", "blocks": [
                {"type": "terms", "items": [["TODO: term", "TODO: definition"]]},
                {"type": "markdown", "md": {"file": "learn.md"}},
                {"type": "callout", "style": "warn", "title": "Common mistakes", "md": "TODO: the 2 to 4 classic mistakes."},
                {"type": "callout", "style": "exam", "title": "On the exam", "md": "TODO: how this course tests it."}]},
            {"id": "examples", "title": "Examples", "blocks": [
                {"type": "worked_example", "title": "TODO: example title", "problem": "TODO: the problem.",
                 "steps": [{"md": "TODO: the first step.", "why": "TODO: why this step."}], "answer": "TODO: the answer."}]},
            {"id": "practice", "title": "Practice", "blocks": [
                {"type": "problem_set", "problems": ["practice-01"]}]},
            {"id": "review", "title": "Exam review", "blocks": [
                {"type": "flashcards", "title": "Flashcards", "cards": [["TODO: front", "TODO: back"]]},
                {"type": "checklist", "id": "can-do", "title": "I can…", "items": ["TODO: I can …"]}]},
        ]})
    problem = {
        "title": "TODO: problem title", "difficulty": 1, "minutes": 2,
        "vars": {"a": {"int": [2, 9]}, "b": {"int": [2, 9]}, "p": {"expr": "a*b"}},
        "where": ["a*b != a + b"],
        "answers": {"answer": {"type": "number", "value": "a*b",
                               "feedback": [{"answer": "a+b", "message": "That's the sum. Multiply instead."}]}},
        "hints": ["TODO: the idea.", "TODO: a guiding question.", "TODO: the next concrete step."],
        "tests": {"answer": {"right": ["[$b]*[$a]"], "wrong": ["[$a]+[$b]"]}},
    }
    write(os.path.join(folder, "lesson.json"), lesson)
    write_text(os.path.join(folder, "learn.md"), LEARN_MD)
    write(os.path.join(folder, "problems", "practice-01.json"), problem)
    write_text(os.path.join(folder, "problems", "practice-01.md"), PROBLEM_MD)
    unit.setdefault("lessons", []).append(lid)
    write(path, c)
    print("Made courses/%s/lessons/%s/ and listed it in unit %s." % (cid, lid, uid))
    print("Fill in the TODOs, then check: python3 ../mindgate/tools/check_content.py . --course %s" % cid)


# ------------------------------------------------------------------------------------------------ exam
def new_exam(a):
    cid = ask(a.course, "Course id", check=ident("course"))
    path = course_path(cid)
    c = read(path)
    eid = ask(a.id, "Exam id (e.g. exam1, final)", check=ident("exam"))
    if any(e.get("id") == eid for e in c.get("exams", [])):
        raise Stop("%s already has an exam %r" % (cid, eid))
    exam = {"id": eid, "title": ask(a.title, "Title (e.g. Exam 1)")}
    when = ask(a.at, "Date (e.g. 2027-02-24, or 2027-02-24T19:00)", check=date)
    exam["at"] = when
    units = [u.get("id") for u in c.get("units", [])]
    for uid in ([a.after_unit] if a.after_unit else []) + (a.covers.split(",") if a.covers else []):
        if uid not in units:
            raise Stop("%s has no unit %r (it has: %s)" % (cid, uid, ", ".join(units) or "none yet"))
    if a.after_unit:
        exam["after_unit"] = a.after_unit
    if a.covers:
        exam["covers_units"] = a.covers.split(",")
    exam["covers_text"] = "TODO: what it covers"
    exam["format_text"] = "TODO: format, e.g. 25 multiple choice, 75 min"
    c.setdefault("exams", []).append(exam)
    write(path, c)
    print("Added %s to %s." % (eid, cid))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="what", required=True)
    p = sub.add_parser("course", help="a new course folder, course.json, and its place in mindgate.json")
    p.add_argument("id", nargs="?"); p.add_argument("--code"); p.add_argument("--title"); p.add_argument("--term")
    p.add_argument("--icon", choices=sorted(ICONS))
    p = sub.add_parser("unit", help="a unit at the end of a course's units")
    p.add_argument("course", nargs="?"); p.add_argument("id", nargs="?"); p.add_argument("--title")
    p.add_argument("--from", dest="start"); p.add_argument("--to", dest="end")
    p = sub.add_parser("lesson", help="a lesson skeleton, listed at the end of a unit (the last unit unless --unit)")
    p.add_argument("course", nargs="?"); p.add_argument("id", nargs="?"); p.add_argument("--title")
    p.add_argument("--unit"); p.add_argument("--section"); p.add_argument("--minutes", type=int, default=45)
    p = sub.add_parser("exam", help="an exam with its date")
    p.add_argument("course", nargs="?"); p.add_argument("id", nargs="?"); p.add_argument("--title"); p.add_argument("--at")
    p.add_argument("--after-unit"); p.add_argument("--covers", help="unit ids for practice exams, comma-separated")
    a = ap.parse_args()
    try:
        {"course": new_course, "unit": new_unit, "lesson": new_lesson, "exam": new_exam}[a.what](a)
    except Stop as e:
        print("new.py: %s" % e, file=sys.stderr)
        sys.exit(2)
    except (KeyboardInterrupt, EOFError):
        print()
        sys.exit(130)


if __name__ == "__main__":
    main()
