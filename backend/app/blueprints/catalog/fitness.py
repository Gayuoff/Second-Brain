"""Fitness: a training plan on the calendar, this week's sessions, a workout log and goals."""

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
    cond,
    day,
    fld,
    obj,
    one,
    opt,
    select,
    view,
)

WHEN_CHOSEN = ShowIf(question="focus", includes="fitness")

QUESTIONS = [
    Question(
        key="fitness_goal",
        prompt="What's your goal?",
        kind="single",
        show_if=WHEN_CHOSEN,
        choices=[
            Choice(key="race", label="Run a race", icon="route"),
            Choice(key="strength", label="Get stronger", icon="dumbbell"),
            Choice(key="move", label="Move every day", icon="heart-pulse"),
        ],
    ),
    Question(
        key="fitness_days",
        prompt="How often can you train?",
        kind="single",
        show_if=WHEN_CHOSEN,
        choices=[
            Choice(key="few", label="2–3 days a week"),
            Choice(key="most", label="4–5 days a week"),
            Choice(key="daily", label="Every day"),
        ],
    ),
]

TRAINING_DAYS = {"few": [1, 3, 5], "most": [1, 2, 4, 5, 6], "daily": [0, 1, 2, 3, 4, 5, 6]}

# (session title, kind, minutes, distance in km or None, effort) cycled over the training days.
SESSIONS = {
    "race": [("Easy run", "run", 30, 5.0, "easy"), ("Intervals", "run", 40, 6.0, "hard"),
             ("Long run", "run", 60, 10.0, "moderate"), ("Mobility", "yoga", 20, None, "easy")],
    "strength": [("Lower body", "strength", 45, None, "hard"),
                 ("Upper body", "strength", 45, None, "hard"),
                 ("Core & mobility", "yoga", 30, None, "easy")],
    "move": [("Brisk walk", "walk", 30, 3.0, "easy"), ("Yoga flow", "yoga", 25, None, "easy"),
             ("Bike ride", "ride", 40, 12.0, "moderate")],
}
GOALS = {
    "race": ("Run a 10K race", 56),
    "strength": ("Squat my bodyweight", 90),
    "move": ("Move 30 minutes every day", 30),
}


def build(answers: Answers, today: date) -> Fragment:
    goal = one(answers, "fitness_goal", list(SESSIONS), "move")
    frequency = one(answers, "fitness_days", list(TRAINING_DAYS), "few")

    types = [
        obj("workout", "Workout", "dumbbell", [
            select("kind", "Kind", [
                opt("run", "Run", "#f97316"),
                opt("strength", "Strength", "#8b5cf6"),
                opt("walk", "Walk", "#22c55e"),
                opt("ride", "Ride", "#0ea5e9"),
                opt("yoga", "Yoga", "#ec4899"),
            ]),
            select("status", "Status", [opt("planned", "Planned", "#94a3b8"),
                                        opt("done", "Done", "#22c55e")]),
            fld("date", "Date", "date"),
            fld("minutes", "Minutes", "number"),
            fld("distance_km", "Distance (km)", "number"),
            select("effort", "Effort", [opt("easy", "Easy", "#22c55e"),
                                        opt("moderate", "Moderate", "#f59e0b"),
                                        opt("hard", "Hard", "#ef4444")]),
            fld("notes", "How it felt", "long_text"),
        ]),
        obj("fitness_goal", "Goal", "target", [
            fld("target_date", "Target date", "date"),
            select("status", "Status", [opt("active", "Active", "#3b82f6"),
                                        opt("achieved", "Achieved", "#22c55e")]),
        ]),
    ]
    views = [
        view("this_week", "Coming up", "list", "workout",
             where=[cond("status", "eq", "planned")], sort=[("date", "asc")],
             fields=["date", "minutes"]),
        view("training_plan", "Training plan", "calendar", "workout", date_field="date"),
        view("workout_log", "Workout log", "logger", "workout",
             where=[cond("status", "eq", "done")], sort=[("date", "desc")],
             fields=["kind", "minutes", "distance_km", "effort"]),
        view("fitness_goals", "Goals", "list", "fitness_goal", fields=["target_date", "status"]),
    ]
    blocks = [("training_plan", 8, 11), ("this_week", 4, 11), ("workout_log", 8, 9),
              ("fitness_goals", 4, 9)]

    s = Starter("fitness")
    sessions = SESSIONS[goal]
    for index, offset in enumerate(TRAINING_DAYS[frequency]):
        title, kind, minutes, distance, effort = sessions[index % len(sessions)]
        s.add("workout", title, {"kind": kind, "status": "planned", "date": day(today, offset),
                                 "minutes": minutes, "distance_km": distance, "effort": effort})
    for index, offset in enumerate([-1, -3, -5]):
        title, kind, minutes, distance, effort = sessions[index % len(sessions)]
        s.add("workout", title, {"kind": kind, "status": "done", "date": day(today, offset),
                                 "minutes": minutes, "distance_km": distance, "effort": effort})
    goal_title, goal_days = GOALS[goal]
    s.add("fitness_goal", goal_title, {"target_date": day(today, goal_days), "status": "active"})

    return Fragment(
        page_key="training", page_title="Training", page_icon="dumbbell", blocks=blocks,
        home_view="this_week", types=types, views=views, items=s.items,
        done=Done("workout", "status", "done"), name="My Training",
    )


BLUEPRINT = Blueprint(
    key="fitness",
    label="Fitness",
    icon="dumbbell",
    description="Training plan, workout log, goals",
    questions=QUESTIONS,
    build=build,
    suggested_style="arcade",
    accent="#f97316",
)
