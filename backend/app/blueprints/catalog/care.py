"""Health & care: daily medicines, appointments, family contacts and health readings.

Starter data is illustrative only; the workspace organises care and never gives medical advice.
"""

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

WHEN_CHOSEN = ShowIf(question="focus", includes="care")
NEEDS = ["medicines", "appointments", "contacts", "readings"]

QUESTIONS = [
    Question(
        key="care_for",
        prompt="Who is it for?",
        kind="single",
        show_if=WHEN_CHOSEN,
        choices=[
            Choice(key="me", label="Me", icon="user"),
            Choice(key="someone", label="Someone I care for", icon="heart-handshake"),
        ],
    ),
    Question(
        key="care_needs",
        prompt="What would help most?",
        help="Pick all that apply.",
        kind="multi",
        show_if=WHEN_CHOSEN,
        choices=[
            Choice(key="medicines", label="Remembering medicines", icon="pill"),
            Choice(key="appointments", label="Appointments", icon="calendar-check"),
            Choice(key="contacts", label="Family & doctors' numbers", icon="phone"),
            Choice(key="readings", label="Health readings", icon="heart-pulse",
                   description="Blood pressure, sugar, weight"),
        ],
    ),
]


def build(answers: Answers, today: date) -> Fragment:
    for_someone = one(answers, "care_for", ["me", "someone"], "me") == "someone"
    needs = [n for n in chosen(answers, "care_needs", NEEDS[:3]) if n in NEEDS] or NEEDS[:3]

    types: list[dict] = []
    views: list[dict] = []
    blocks = []
    s = Starter("care")

    if "medicines" in needs:
        types.append(obj("medicine", "Medicine", "pill", [
            fld("taken_today", "Taken today", "checkbox"),
            fld("dose", "Dose", "text"),
            select("times", "When", [opt("morning", "Morning", "#facc15"),
                                     opt("afternoon", "Afternoon", "#fb923c"),
                                     opt("evening", "Evening", "#8b5cf6"),
                                     opt("night", "Night", "#1e3a8a")], multi=True),
            fld("notes", "Notes", "long_text"),
        ]))
        views.append(view("medicines", "Today's medicines", "list", "medicine",
                          fields=["dose", "times"]))
        blocks.append(("medicines", 6, 9))
        for title, dose, times in [("Blood pressure tablet", "1 tablet", ["morning"]),
                                   ("Vitamin D", "1 capsule", ["afternoon"]),
                                   ("Evening tablet", "1 tablet", ["evening"])]:
            s.add("medicine", title, {"dose": dose, "times": times, "taken_today": False})

    if "appointments" in needs:
        types.append(obj("appointment", "Appointment", "calendar-check", [
            fld("when", "When", "datetime"),
            fld("with", "With", "text"),
            fld("place", "Place", "text"),
        ]))
        views.append(view("appointments", "Appointments", "calendar", "appointment",
                          date_field="when"))
        blocks.append(("appointments", 6 if len(blocks) % 2 else 12, 11))
        s.add("appointment", "Check-up", {"when": f"{day(today, 4)}T10:30", "with": "Dr. Rao",
                                          "place": "City Clinic"})
        s.add("appointment", "Eye test", {"when": f"{day(today, 12)}T15:00",
                                          "with": "Vision Centre", "place": "Main Street"})

    if "contacts" in needs:
        types.append(obj("contact", "Contact", "contact", [
            fld("phone", "Phone", "text"),
            select("relation", "Who", [opt("family", "Family", "#ec4899"),
                                       opt("doctor", "Doctor", "#3b82f6"),
                                       opt("friend", "Friend", "#22c55e"),
                                       opt("neighbour", "Neighbour", "#f59e0b")]),
        ]))
        views.append(view("contacts", "Important people", "table", "contact",
                          sort=[("title", "asc")], fields=["relation", "phone"]))
        blocks.append(("contacts", 12, 8))
        for name, phone, relation in [("Priya (daughter)", "555-0101", "family"),
                                      ("Dr. Rao", "555-0142", "doctor"),
                                      ("Mr. Das (next door)", "555-0177", "neighbour")]:
            s.add("contact", name, {"phone": phone, "relation": relation})

    if "readings" in needs:
        types.append(obj("reading", "Reading", "heart-pulse", [
            select("kind", "Kind", [opt("bp", "Blood pressure", "#ef4444"),
                                    opt("sugar", "Blood sugar", "#f59e0b"),
                                    opt("weight", "Weight", "#3b82f6")]),
            fld("value", "Value", "text"),
            fld("measured_at", "Measured", "datetime"),
        ]))
        views.append(view("readings", "Health readings", "logger", "reading",
                          sort=[("measured_at", "desc")], fields=["kind", "value", "measured_at"]))
        blocks.append(("readings", 12, 8))
        s.add("reading", "Morning reading", {"kind": "bp", "value": "128/82",
                                             "measured_at": f"{day(today, -1)}T08:00"})

    # Ticking off medicines is the daily win; without them there is nothing to complete.
    done = Done("medicine", "taken_today", True) if "medicines" in needs else None
    return Fragment(
        page_key="care", page_title="Care" if for_someone else "My health", page_icon="heart-pulse",
        blocks=blocks, home_view=views[0]["key"], types=types, views=views, items=s.items,
        done=done, name="Family Care" if for_someone else "My Health",
    )


BLUEPRINT = Blueprint(
    key="care",
    label="Health & family",
    icon="heart-pulse",
    description="Medicines, appointments, family numbers",
    questions=QUESTIONS,
    build=build,
    suggested_style="library",
    accent="#0d9488",
)
