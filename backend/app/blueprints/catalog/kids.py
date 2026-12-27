"""Kids' homework quests: homework as quests with stars, for the student or a parent."""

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
    cond,
    day,
    fld,
    obj,
    one,
    opt,
    select,
    view,
)

WHEN_CHOSEN = ShowIf(question="focus", includes="kids")

SUBJECTS = {
    "math": ("Math", "#3b82f6"),
    "science": ("Science", "#22c55e"),
    "english": ("English", "#f59e0b"),
    "languages": ("Languages", "#ec4899"),
    "art": ("Art", "#a855f7"),
    "history": ("History", "#b45309"),
}

QUESTIONS = [
    Question(
        key="kids_role",
        prompt="Who's using it?",
        kind="single",
        show_if=WHEN_CHOSEN,
        choices=[
            Choice(key="student", label="I'm the student", icon="star"),
            Choice(key="parent", label="I'm a parent", icon="users"),
        ],
    ),
    Question(
        key="kids_subjects",
        prompt="Which subjects have homework?",
        help="Pick all that apply.",
        kind="multi",
        show_if=WHEN_CHOSEN,
        choices=[Choice(key=key, label=label) for key, (label, _) in SUBJECTS.items()],
    ),
]

# A starter quest per subject: (title, due in days, stars).
QUESTS = {
    "math": ("Fractions worksheet", 1, 3),
    "science": ("Plant growth diary", 3, 5),
    "english": ("Read chapter 4 and summarise", 2, 3),
    "languages": ("Learn 10 new words", 4, 2),
    "art": ("Draw your favourite animal", 5, 2),
    "history": ("Timeline of the pharaohs", 6, 4),
}


def build(answers: Answers, today: date) -> Fragment:
    parent = one(answers, "kids_role", ["student", "parent"], "student") == "parent"
    subjects = [k for k in chosen(answers, "kids_subjects", ["math", "science", "english"])
                if k in SUBJECTS] or ["math", "science", "english"]

    types = [
        obj("quest", "Quest", "trophy", [
            select("status", "Status", [
                opt("todo", "To do", "#94a3b8"),
                opt("doing", "On it", "#3b82f6"),
                opt("done", "Done!", "#22c55e"),
            ]),
            select("subject", "Subject", [opt(k, *SUBJECTS[k]) for k in subjects]),
            fld("due", "Due", "date"),
            fld("stars", "Stars", "number"),
        ]),
    ]
    views = [
        view("quest_board", "Quest board", "board", "quest", group_by="status",
             sort=[("due", "asc")], fields=["subject", "due", "stars"]),
        view("quest_calendar", "Due dates", "calendar", "quest", date_field="due"),
    ]
    blocks = [("quest_board", 12, 9), ("quest_calendar", 12, 11)]
    home_view = "quest_board"
    if parent:
        views.append(view("still_to_do", "Still to do this week", "list", "quest",
                          where=[cond("status", "neq", "done")], sort=[("due", "asc")],
                          fields=["subject", "due"]))
        blocks.insert(1, ("still_to_do", 12, 6))
        home_view = "still_to_do"

    s = Starter("kids")
    for index, subject in enumerate(subjects):
        title, due, stars = QUESTS[subject]
        status = "done" if index == 0 else "doing" if index == 1 else "todo"
        s.add("quest", title, {"status": status, "subject": subject, "due": day(today, due),
                               "stars": stars})

    return Fragment(
        page_key="quests", page_title="Homework quests", page_icon="trophy", blocks=blocks,
        home_view=home_view, types=types, views=views, items=s.items,
        done=Done("quest", "status", "done"), name="Quest HQ",
    )


BLUEPRINT = Blueprint(
    key="kids",
    label="Kids' homework",
    icon="trophy",
    description="Homework as quests with stars",
    questions=QUESTIONS,
    build=build,
    suggested_style="playful",
    accent="#8b5cf6",
)
