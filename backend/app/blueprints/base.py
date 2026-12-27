"""The blueprint kit: interview questions, a fragment format, and helpers to write blueprints.

A blueprint turns interview answers into a fragment of a workspace (types, views, a page and
starter items) in wire format. The composer merges fragments and validates the result, so a
blueprint can never put an invalid workspace in front of someone.
"""

from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Literal

from pydantic import JsonValue

from app.domain.base import DomainModel, Icon, Key
from app.domain.spec import GRID_COLUMNS

Answers = dict[str, str | list[str]]


# --- Interview ------------------------------------------------------------------------------------


class Choice(DomainModel):
    key: Key
    label: str
    icon: Icon | None = None
    description: str | None = None


class ShowIf(DomainModel):
    """Ask a question only when an earlier answer includes a choice."""

    question: Key
    includes: Key


class Question(DomainModel):
    key: Key
    prompt: str
    help: str | None = None
    kind: Literal["single", "multi", "text", "style", "motivation"]
    choices: list[Choice] = []
    show_if: ShowIf | None = None
    required: bool = True


class Interview(DomainModel):
    questions: list[Question]


# --- Fragments ------------------------------------------------------------------------------------


class Link(DomainModel):
    """A relation from a starter item to another, by the other's ref. `kind` is the field key."""

    kind: Key
    to: str


class StarterItem(DomainModel):
    """An item a new workspace starts with, so it feels lived-in from the first second."""

    ref: str
    type: Key
    title: str
    data: dict[str, JsonValue] = {}
    links: list[Link] = []


@dataclass(frozen=True)
class Done:
    """When an item of this blueprint counts as done: drives progress rings and XP."""

    type: str
    field: str
    value: JsonValue


Block = tuple[str, int, int]
"""A view placed on a page: (view key, width in columns, height in rows)."""


@dataclass
class Fragment:
    page_key: str
    page_title: str
    page_icon: str
    blocks: list[Block]
    home_view: str
    types: list[dict]
    views: list[dict]
    items: list[StarterItem]
    done: Done | None
    """None when the scenario has nothing to complete (then no progress ring or XP)."""
    name: str
    """The workspace name when this is the only blueprint chosen."""


@dataclass(frozen=True)
class Blueprint:
    key: str
    label: str
    icon: str
    description: str
    questions: list[Question]
    build: Callable[[Answers, date], Fragment]
    suggested_style: str = "minimal"
    accent: str = "#6366f1"


# --- Answer helpers -------------------------------------------------------------------------------


def chosen(answers: Answers, key: str, default: list[str] | None = None) -> list[str]:
    """A multi-choice answer as a list (the default when unanswered or empty)."""
    value = answers.get(key)
    if isinstance(value, str):
        value = [value]
    return list(value) if value else list(default or [])


def one(answers: Answers, key: str, allowed: list[str], default: str) -> str:
    """A single-choice answer, or the default when unanswered or not one of `allowed`."""
    value = answers.get(key)
    if isinstance(value, list):
        value = value[0] if value else None
    return value if value in allowed else default


def day(today: date, offset: int) -> str:
    return (today + timedelta(days=offset)).isoformat()


# --- Spec helpers (wire format) -------------------------------------------------------------------


def opt(key: str, label: str, color: str | None = None) -> dict:
    return {"key": key, "label": label, "color": color}


def select(key: str, label: str, options: list[dict], multi: bool = False) -> dict:
    kind = "multi_select" if multi else "select"
    return {"key": key, "label": label, "type": kind, "options": options}


def fld(key: str, label: str, kind: str, target: str | None = None) -> dict:
    data = {"key": key, "label": label, "type": kind}
    if target:
        data["targetType"] = target
    return data


def obj(key: str, label: str, icon: str, fields: list[dict]) -> dict:
    return {"key": key, "label": label, "icon": icon, "fields": fields}


def cond(field_key: str, op: str, value: JsonValue = None) -> dict:
    return {"field": field_key, "op": op, "value": value}


def view(
    key: str,
    title: str,
    display: str,
    type_key: str,
    *,
    where: list[dict] | None = None,
    sort: list[tuple[str, str]] | None = None,
    group_by: str | None = None,
    date_field: str | None = None,
    fields: list[str] | None = None,
    options: dict | None = None,
) -> dict:
    return {
        "key": key,
        "title": title,
        "display": display,
        "query": {
            "type": type_key,
            "where": where or [],
            "sort": [{"field": f, "dir": d} for f, d in (sort or [])],
        },
        "groupBy": group_by,
        "dateField": date_field,
        "fields": fields or [],
        "options": options or {},
    }


def pack(blocks: list[Block]) -> list[dict]:
    """Lays blocks out left to right, wrapping into rows: never overlaps, never past the grid."""
    placements: list[dict] = []
    x = y = row_height = 0
    for view_key, width, height in blocks:
        width = min(width, GRID_COLUMNS)
        if x + width > GRID_COLUMNS:
            x, y, row_height = 0, y + row_height, 0
        placements.append({"view": view_key, "x": x, "y": y, "w": width, "h": height})
        x += width
        row_height = max(row_height, height)
    return placements


@dataclass
class Starter:
    """Collects starter items for one blueprint; refs are prefixed so blueprints never clash."""

    prefix: str
    items: list[StarterItem] = field(default_factory=list)

    def add(
        self,
        type_key: str,
        title: str,
        data: dict | None = None,
        links: list[tuple[str, str]] | None = None,
    ) -> str:
        ref = f"{self.prefix}{len(self.items) + 1}"
        self.items.append(
            StarterItem(
                ref=ref,
                type=type_key,
                title=title,
                data={k: v for k, v in (data or {}).items() if v is not None},
                links=[Link(kind=kind, to=to) for kind, to in (links or [])],
            )
        )
        return ref
