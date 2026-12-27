"""Reader: a bookshelf, what you're reading now, highlights as a quote wall, notes per book."""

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

WHEN_CHOSEN = ShowIf(question="focus", includes="reader")
YEARLY_GOAL = {"few": 6, "monthly": 12, "lots": 24}

QUESTIONS = [
    Question(
        key="reader_habits",
        prompt="While you read, you…",
        help="Pick all that apply.",
        kind="multi",
        show_if=WHEN_CHOSEN,
        choices=[
            Choice(key="highlight", label="Highlight lines I love", icon="pencil"),
            Choice(key="thoughts", label="Write down my thoughts", icon="notebook-pen"),
            Choice(key="just_read", label="Just read", icon="book-open"),
        ],
    ),
    Question(
        key="reader_pace",
        prompt="How much do you want to read this year?",
        kind="single",
        show_if=WHEN_CHOSEN,
        choices=[
            Choice(key="few", label="A few good books", description="About 6"),
            Choice(key="monthly", label="A book a month", description="12 books"),
            Choice(key="lots", label="As many as I can", description="24 or more"),
        ],
    ),
]


def build(answers: Answers, today: date) -> Fragment:
    habits = chosen(answers, "reader_habits", ["highlight"])
    thoughts = "thoughts" in habits
    highlights = thoughts or "highlight" in habits
    goal = YEARLY_GOAL[one(answers, "reader_pace", list(YEARLY_GOAL), "monthly")]

    types = [
        obj("book", "Book", "book-open", [
            select("status", "Status", [
                opt("want", "Want to read", "#94a3b8"),
                opt("reading", "Reading", "#f59e0b"),
                opt("done", "Finished", "#22c55e"),
            ]),
            fld("author", "Author", "text"),
            fld("progress", "Progress %", "number"),
            fld("rating", "Rating", "number"),
            fld("cover", "Cover image", "url"),
            fld("finished_on", "Finished on", "date"),
        ]),
    ]
    views = [
        view("bookshelf", "Bookshelf", "shelf", "book", group_by="status",
             fields=["author", "progress"], options={"yearlyGoal": goal}),
        view("reading_now", "Reading now", "list", "book",
             where=[cond("status", "eq", "reading")], fields=["author", "progress"]),
    ]
    blocks = [("bookshelf", 12, 10)]

    if highlights:
        highlight_fields = [
            fld("book", "Book", "relation", target="book"),
            fld("page", "Page", "number"),
            select("color", "Colour", [
                opt("yellow", "Yellow", "#facc15"),
                opt("green", "Green", "#4ade80"),
                opt("blue", "Blue", "#60a5fa"),
                opt("pink", "Pink", "#f472b6"),
            ]),
        ]
        if thoughts:
            highlight_fields.append(fld("thought", "My thought", "long_text"))
        types.append(obj("highlight", "Highlight", "bookmark", highlight_fields))
        views.append(view("highlights", "Highlights", "quotes", "highlight",
                          sort=[("created_at", "desc")], fields=["book", "page"],
                          options={"dailyQuote": True}))
        blocks += [("reading_now", 4, 9), ("highlights", 8, 9)]
    else:
        blocks.append(("reading_now", 12, 6))

    if thoughts:
        types.append(obj("book_note", "Book note", "notebook-pen", [
            fld("book", "Book", "relation", target="book"),
            fld("body", "Notes", "long_text"),
        ]))
        views.append(view("book_notes", "Book notes", "doc", "book_note",
                          sort=[("created_at", "desc")]))
        blocks.append(("book_notes", 12, 12))

    # Public-domain books, so the starter library is free to read in full.
    s = Starter("reader")
    meditations = s.add("book", "Meditations",
                        {"status": "reading", "author": "Marcus Aurelius", "progress": 40})
    art_of_war = s.add("book", "The Art of War",
                       {"status": "done", "author": "Sun Tzu", "rating": 4,
                        "finished_on": day(today, -20)})
    s.add("book", "Walden", {"status": "want", "author": "Henry David Thoreau"})
    s.add("book", "Pride and Prejudice", {"status": "want", "author": "Jane Austen"})
    if highlights:
        s.add("highlight",
              "You have power over your mind, not outside events. "
              "Realize this, and you will find strength.",
              {"page": 31, "color": "yellow",
               "thought": "Worry less about what I can't control." if thoughts else None},
              links=[("book", meditations)])
        s.add("highlight", "The happiness of your life depends upon the quality of your thoughts.",
              {"page": 58, "color": "green"}, links=[("book", meditations)])
        s.add("highlight", "In the midst of chaos, there is also opportunity.",
              {"page": 12, "color": "blue"}, links=[("book", art_of_war)])
    if thoughts:
        s.add("book_note", "Meditations: what I'm taking away",
              {"body": "Focus on what is within my control.\n\n"
                       "Review each evening: what did I do well, what can I improve?"},
              links=[("book", meditations)])

    return Fragment(
        page_key="library", page_title="Library", page_icon="library", blocks=blocks,
        home_view="reading_now", types=types, views=views, items=s.items,
        done=Done("book", "status", "done"), name="My Library",
    )


BLUEPRINT = Blueprint(
    key="reader",
    label="Reading",
    icon="book-open",
    description="A bookshelf, highlights and your thoughts",
    questions=QUESTIONS,
    build=build,
    suggested_style="library",
    accent="#b45309",
)
