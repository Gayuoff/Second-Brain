"""Student: assignments, an exam countdown and calendar, flashcards and study sessions."""

from datetime import date

from app.blueprints.base import (
    Answers,
    Blueprint,
    Choice,
    Done,
    Fragment,
    Question,
    ShowIf,
    Starter,
    chosen,
    day,
    fld,
    obj,
    one,
    opt,
    select,
    view,
)

WHEN_CHOSEN = ShowIf(question="focus", includes="student")
FIRST_EXAM_IN_DAYS = {"soon": 10, "month": 40, "later": 90}

QUESTIONS = [
    Question(
        key="student_exams",
        prompt="When are your next exams?",
        kind="single",
        show_if=WHEN_CHOSEN,
        choices=[
            Choice(key="soon", label="In the next 2 weeks", icon="flame"),
            Choice(key="month", label="In 1–2 months", icon="calendar"),
            Choice(key="later", label="Later this year", icon="calendar-days"),
        ],
    ),
    Question(
        key="student_methods",
        prompt="You like to study with…",
        help="Pick all that apply.",
        kind="multi",
        show_if=WHEN_CHOSEN,
        choices=[
            Choice(key="flashcards", label="Flashcards", icon="brain"),
            Choice(key="sessions", label="Timed focus sessions", icon="timer"),
            Choice(key="papers", label="Past papers", icon="file-text"),
        ],
    ),
]

SUBJECTS = ["Mathematics", "Physics", "English"]


def build(answers: Answers, today: date) -> Fragment:
    when = one(answers, "student_exams", list(FIRST_EXAM_IN_DAYS), "month")
    first_exam = FIRST_EXAM_IN_DAYS[when]
    methods = chosen(answers, "student_methods")

    types = [
        obj("subject", "Subject", "graduation-cap", [fld("teacher", "Teacher", "text")]),
        obj("assignment", "Assignment", "clipboard-list", [
            select("status", "Status", [
                opt("todo", "To do", "#94a3b8"),
                opt("doing", "In progress", "#3b82f6"),
                opt("done", "Done", "#22c55e"),
            ]),
            fld("due", "Due", "date"),
            select("priority", "Priority", [
                opt("high", "High", "#ef4444"),
                opt("medium", "Medium", "#f59e0b"),
                opt("low", "Low", "#22c55e"),
            ]),
            fld("subject", "Subject", "relation", target="subject"),
        ]),
        obj("exam", "Exam", "flag", [
            fld("date", "Date", "date"),
            select("prepared", "Prepared", [
                opt("not_started", "Not started", "#ef4444"),
                opt("revising", "Revising", "#f59e0b"),
                opt("ready", "Ready", "#22c55e"),
            ]),
            fld("subject", "Subject", "relation", target="subject"),
        ]),
    ]
    views = [
        view("assignments", "Assignments", "board", "assignment", group_by="status",
             sort=[("due", "asc")], fields=["due", "priority", "subject"]),
        view("exam_countdown", "Exam countdown", "list", "exam",
             sort=[("date", "asc")], fields=["date", "prepared"]),
        view("exam_calendar", "Exam calendar", "calendar", "exam", date_field="date"),
    ]
    blocks = [("assignments", 12, 9), ("exam_calendar", 8, 11), ("exam_countdown", 4, 11)]

    if "flashcards" in methods:
        types.append(obj("flashcard", "Flashcard", "brain", [
            fld("answer", "Answer", "long_text"),
            fld("subject", "Subject", "relation", target="subject"),
            fld("box", "Box", "number"),
        ]))
        views.append(view("flashcards", "Flashcards", "flashcards", "flashcard",
                          fields=["subject"]))
    if "sessions" in methods:
        types.append(obj("study_session", "Study session", "timer", [
            fld("date", "Date", "date"),
            fld("minutes", "Minutes", "number"),
            fld("subject", "Subject", "relation", target="subject"),
        ]))
        views.append(view("study_log", "Study log", "logger", "study_session",
                          sort=[("date", "desc")], fields=["minutes", "subject"]))
    extra = [v["key"] for v in views if v["key"] in ("flashcards", "study_log")]
    blocks += [(key, 12 // len(extra), 9) for key in extra]

    s = Starter("student")
    subjects = {name: s.add("subject", name) for name in SUBJECTS}
    for title, status, due, priority, subject in [
        ("Calculus problem set 4", "doing", 2, "high", "Mathematics"),
        ("Lab report: pendulum", "todo", 5, "medium", "Physics"),
        ("Essay draft: modern poetry", "todo", 8, "medium", "English"),
        ("Vectors worksheet", "done", -2, "low", "Mathematics"),
    ]:
        s.add("assignment", title, {"status": status, "due": day(today, due), "priority": priority},
              links=[("subject", subjects[subject])])
    if "papers" in methods:
        for offset, subject in enumerate(SUBJECTS):
            s.add("assignment", f"Past paper: {subject}",
                  {"status": "todo", "due": day(today, first_exam - 5 + offset),
                   "priority": "high"},
                  links=[("subject", subjects[subject])])
    for offset, subject, prepared in [(0, "Mathematics", "revising"), (3, "Physics", "not_started"),
                                      (6, "English", "not_started")]:
        s.add("exam", f"{subject} exam",
              {"date": day(today, first_exam + offset), "prepared": prepared},
              links=[("subject", subjects[subject])])
    if "flashcards" in methods:
        for front, back, subject in [
            ("Derivative of sin x", "cos x", "Mathematics"),
            ("Newton's second law", "F = m × a", "Physics"),
            ("What is a sonnet?", "A 14-line poem with a set rhyme scheme", "English"),
        ]:
            s.add("flashcard", front, {"answer": back, "box": 1},
                  links=[("subject", subjects[subject])])
    if "sessions" in methods:
        for offset, minutes, subject in [(-1, 50, "Mathematics"), (-2, 25, "Physics")]:
            s.add("study_session", f"{subject} focus", {"date": day(today, offset),
                                                         "minutes": minutes},
                  links=[("subject", subjects[subject])])

    return Fragment(
        page_key="study", page_title="Study", page_icon="graduation-cap", blocks=blocks,
        home_view="exam_countdown", types=types, views=views, items=s.items,
        done=Done("assignment", "status", "done"), name="Study HQ",
    )


BLUEPRINT = Blueprint(
    key="student",
    label="Studying",
    icon="graduation-cap",
    description="Assignments, exams, flashcards",
    questions=QUESTIONS,
    build=build,
    suggested_style="minimal",
    accent="#0ea5e9",
)
