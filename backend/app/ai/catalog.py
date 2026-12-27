"""What the Architect AI may build with. Every name here must be something the app can render.

ICON_NAMES mirrors the frontend's curated icon set (frontend/src/design/icons.ts); the frontend's
tests check it can draw every one (via shared/fixtures/icon_names.json).
"""

_ICONS = """
alarm-clock apple archive baby badge-check banknote bed bell bike book-heart bookmark book-open
brain briefcase bug building calendar calendar-check calendar-days camera car chart-column
chart-line chart-pie circle-check clipboard-list clock cloud code coffee compass contact cpu
database dog droplet dumbbell factory file file-plus file-text film flag flame flask-conical
folder gamepad-2 gift git-branch globe goal graduation-cap guitar hammer handshake headphones
heart heart-handshake heart-pulse hospital hourglass house image inbox kanban key landmark
layout-dashboard leaf library lightbulb link list list-checks list-todo lock mail map map-pin
megaphone message-circle mic milestone monitor moon mountain music newspaper notebook-pen
package paintbrush palette pencil pen-tool phone piggy-bank pill plane presentation receipt
repeat rocket route scale school scissors server settings shield shirt shopping-cart sparkles
square-check sprout star stethoscope store sun table table-2 tag target terminal timer trophy
truck user users utensils video wallet wrench zap
"""
ICON_NAMES = sorted(_ICONS.split())

# (display, what it's for, what it needs) — the blocks the AI combines. Generic: any item type.
DISPLAYS = [
    ("list", "a simple list; shows a checkbox when the type has a checkbox field", "nothing"),
    ("board", "kanban columns, one per option of a select field", "groupBy = a select field"),
    ("table", "spreadsheet; every field editable in place", "nothing"),
    ("calendar", "month grid of items placed on a date", "dateField = a date or datetime field"),
    ("doc", "documents with a list beside an editor; for long text", "a long_text field"),
    ("shelf", "a visual grid of cards or covers, grouped by a select field if given",
     "optional groupBy = a select field"),
    ("quotes", "a wall of short text cards (quotes, ideas, sayings)", "nothing"),
    ("logger", "quick entry of things that happened, grouped by day, with totals",
     "a date or datetime field to log against; number fields get weekly totals"),
    ("flashcards", "flip cards to review: title is the front", "a long_text field for the back"),
    ("progress", "completion ring or XP for items reaching a value",
     'options {"metric": "completion", "field": <select or checkbox key>, "value": <done value>}'),
]

FIELD_TYPES = [
    ("text", "short text"),
    ("long_text", "paragraphs"),
    ("number", "a number"),
    ("checkbox", "true/false"),
    ("date", "a day, YYYY-MM-DD"),
    ("datetime", "a day and time, YYYY-MM-DDTHH:MM"),
    ("select", "one of its options (needs options with key, label, color)"),
    ("multi_select", "a list of its options' keys"),
    ("relation", "a link to another item (needs targetType); values are links, not data"),
    ("url", "a web address"),
]

STYLES = {
    "minimal": "clean and focused",
    "library": "warm, paper and serif type",
    "playful": "bright, rounded, friendly",
    "arcade": "bold, dark, game-like",
}

MOTIVATIONS = {
    "none": "no scores",
    "gentle": "progress rings and streaks",
    "gamified": "XP, levels, badges",
    "competitive": "challenges",
}
