"""Work: tasks, a deals pipeline, time tracking and invoices, picked to fit how someone works."""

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

WHEN_CHOSEN = ShowIf(question="focus", includes="work")
TRACKS = ["tasks", "deals", "hours", "invoices"]

QUESTIONS = [
    Question(
        key="work_kind",
        prompt="How do you work?",
        kind="single",
        show_if=WHEN_CHOSEN,
        choices=[
            Choice(key="clients", label="With clients (freelance)", icon="handshake"),
            Choice(key="team", label="In a team", icon="users"),
            Choice(key="business", label="I run a business", icon="store"),
        ],
    ),
    Question(
        key="work_track",
        prompt="What do you want to keep track of?",
        help="Pick all that apply.",
        kind="multi",
        show_if=WHEN_CHOSEN,
        choices=[
            Choice(key="tasks", label="Tasks & projects", icon="list-todo"),
            Choice(key="deals", label="Leads & deals", icon="target"),
            Choice(key="hours", label="Time & hours", icon="clock"),
            Choice(key="invoices", label="Invoices & money", icon="receipt"),
        ],
    ),
]

STATUS = [opt("todo", "To do", "#94a3b8"), opt("doing", "Doing", "#3b82f6"),
          opt("done", "Done", "#22c55e")]


def build(answers: Answers, today: date) -> Fragment:
    kind = one(answers, "work_kind", ["clients", "team", "business"], "clients")
    default = ["tasks", "deals"] if kind != "team" else ["tasks"]
    tracks = [t for t in chosen(answers, "work_track", default) if t in TRACKS] or ["tasks"]
    client = "Client" if kind != "team" else "Team"

    types: list[dict] = []
    views: list[dict] = []
    blocks = []
    s = Starter("work")

    if "tasks" in tracks:
        types.append(obj("task", "Task", "list-todo", [
            select("status", "Status", STATUS),
            fld("due", "Due", "date"),
            select("priority", "Priority", [opt("high", "High", "#ef4444"),
                                            opt("medium", "Medium", "#f59e0b"),
                                            opt("low", "Low", "#22c55e")]),
            fld("project", "Project", "text"),
        ]))
        views.append(view("tasks", "Tasks", "board", "task", group_by="status",
                          sort=[("due", "asc")], fields=["due", "priority", "project"]))
        blocks.append(("tasks", 12, 9))
        for title, status, due, priority, project in [
            ("Send proposal draft", "doing", 1, "high", "Website redesign"),
            ("Review feedback", "todo", 3, "medium", "Website redesign"),
            ("Plan next sprint", "todo", 5, "medium", "Internal"),
            ("Kick-off call", "done", -2, "low", "Brand refresh"),
        ]:
            s.add("task", title, {"status": status, "due": day(today, due), "priority": priority,
                                  "project": project})

    if "deals" in tracks:
        types.append(obj("deal", "Deal", "target", [
            select("stage", "Stage", [opt("lead", "Lead", "#94a3b8"),
                                      opt("proposal", "Proposal sent", "#3b82f6"),
                                      opt("won", "Won", "#22c55e"),
                                      opt("lost", "Lost", "#ef4444")]),
            fld("value", "Value", "number"),
            fld("client", client, "text"),
            fld("next_step", "Next step on", "date"),
        ]))
        views.append(view("pipeline", "Pipeline", "board", "deal", group_by="stage",
                          fields=["client", "value", "next_step"]))
        blocks.append(("pipeline", 12, 9))
        for title, stage, value, who, step in [
            ("Website redesign", "proposal", 4800, "Acme Ltd", 2),
            ("Brand refresh", "won", 2500, "Bloom Café", 7),
            ("Mobile app MVP", "lead", 12000, "Nova Labs", 4),
        ]:
            s.add("deal", title, {"stage": stage, "value": value, "client": who,
                                  "next_step": day(today, step)})

    if "hours" in tracks:
        types.append(obj("time_entry", "Time entry", "clock", [
            fld("date", "Date", "date"),
            fld("hours", "Hours", "number"),
            fld("project", "Project", "text"),
            fld("billable", "Billable", "checkbox"),
        ]))
        views.append(view("hours", "Hours", "logger", "time_entry", sort=[("date", "desc")],
                          fields=["hours", "project"]))
        blocks.append(("hours", 6, 9))
        for offset, hours, project in [(-1, 3.5, "Website redesign"), (-2, 2.0, "Brand refresh")]:
            s.add("time_entry", f"{project} work", {"date": day(today, offset), "hours": hours,
                                                   "project": project, "billable": True})

    if "invoices" in tracks:
        types.append(obj("invoice", "Invoice", "receipt", [
            select("status", "Status", [opt("draft", "Draft", "#94a3b8"),
                                        opt("sent", "Sent", "#3b82f6"),
                                        opt("paid", "Paid", "#22c55e")]),
            fld("amount", "Amount", "number"),
            fld("client", client, "text"),
            fld("due", "Due", "date"),
        ]))
        views.append(view("invoices", "Invoices", "table", "invoice", sort=[("due", "asc")],
                          fields=["status", "amount", "client", "due"]))
        blocks.append(("invoices", 6 if "hours" in tracks else 12, 9))
        s.add("invoice", "INV-001 Brand refresh", {"status": "sent", "amount": 1250,
                                                  "client": "Bloom Café", "due": day(today, 10)})
        s.add("invoice", "INV-002 Discovery", {"status": "paid", "amount": 600,
                                              "client": "Acme Ltd", "due": day(today, -5)})

    done = (Done("task", "status", "done") if "tasks" in tracks
            else Done("deal", "stage", "won") if "deals" in tracks
            else Done("invoice", "status", "paid") if "invoices" in tracks
            else None)
    return Fragment(
        page_key="work", page_title="Work", page_icon="briefcase", blocks=blocks,
        home_view=views[0]["key"], types=types, views=views, items=s.items, done=done,
        name="Work HQ",
    )


BLUEPRINT = Blueprint(
    key="work",
    label="Work",
    icon="briefcase",
    description="Tasks, clients, hours, invoices",
    questions=QUESTIONS,
    build=build,
    suggested_style="minimal",
    accent="#4f46e5",
)
