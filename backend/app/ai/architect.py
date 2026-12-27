"""The Architect: a description becomes an app, and a request becomes a change to one.

The model only ever proposes a spec (configuration, never code). Every proposal is checked by the
same validator as human edits; when it fails, the problems go back to the model for one more try.
Without a working model, building falls back to the closest templates, so it always works.
"""

import json
import re
from datetime import date
from functools import cache
from typing import Literal

from pydantic import Field, ValidationError

from app.ai.catalog import DISPLAYS, FIELD_TYPES, ICON_NAMES, MOTIVATIONS, STYLES
from app.ai.llm import LLM, LLMError
from app.blueprints.base import StarterItem
from app.blueprints.catalog import BLUEPRINTS
from app.blueprints.composer import compose, starter_item_errors
from app.domain.base import DomainModel
from app.domain.spec import Spec

ATTEMPTS = 2
_HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


class ArchitectError(Exception):
    """The request can't be done right now; `message` is safe to show. `status` is the HTTP code."""

    def __init__(self, message: str, status: int) -> None:
        super().__init__(message)
        self.status = status


class DescribeRequest(DomainModel):
    description: str = Field(min_length=1, max_length=4000)
    today: date | None = None


class DescribeResult(DomainModel):
    spec: Spec
    items: list[StarterItem]
    source: Literal["ai", "template"]
    notes: list[str] = []


class ChangeRequest(DomainModel):
    spec: Spec
    instruction: str = Field(min_length=1, max_length=2000)


class ChangeResult(DomainModel):
    spec: Spec
    summary: str
    removed_types: list[str] = []
    """Item types the change removed. Their items stay stored but no longer show; undo restores."""


# --- Building -------------------------------------------------------------------------------------


def describe(description: str, today: date, llm: LLM | None) -> DescribeResult:
    """A complete app (spec and starter items) for what someone described."""
    if llm is None:
        note = "The AI is off, so this started from templates."
        return _from_templates(description, today, note)
    task = _describe_task(description, today)
    problems: str | None = None
    for _ in range(ATTEMPTS):
        try:
            reply = llm.generate_json(system_rules(), _with_problems(task, problems))
        except LLMError as error:
            return _from_templates(description, today, f"{error} This started from templates.")
        try:
            data = _object(reply)
            spec = Spec.model_validate(sanitize_spec(data["spec"]))
            items = [StarterItem.model_validate(i) for i in data.get("items") or []]
        except (KeyError, TypeError, ValueError, ValidationError) as error:
            problems = _explain(error)
            continue
        kept, skipped = _usable_items(spec, items)
        notes = [f"Skipped {skipped} starter item(s) that didn't fit."] if skipped else []
        return DescribeResult(spec=spec, items=kept, source="ai", notes=notes)
    note = "The AI's design didn't pass our checks, so this started from templates."
    return _from_templates(description, today, note)


# Words that suggest a template, for when the AI is unavailable.
TEMPLATE_HINTS = {
    "reader": ["read", "book", "novel", "kindle", "highlight", "quote", "library"],
    "student": ["study", "exam", "college", "university", "assignment", "semester", "course",
                "lecture", "revision"],
    "fitness": ["run", "gym", "workout", "fitness", "marathon", "exercise", "training", "yoga",
                "5k", "10k", "steps", "weight"],
    "kids": ["kid", "child", "son", "daughter", "homework", "grade", "school"],
    "care": ["medicine", "health", "doctor", "appointment", "mum", "mom", "dad", "elderly",
             "care", "blood", "pill"],
    "work": ["work", "client", "freelance", "business", "project", "team", "invoice", "sales",
             "customer", "order", "shop", "task", "deadline", "meeting"],
}


def match_templates(description: str) -> list[str]:
    """The templates whose hints appear in the description, best first (at least one)."""
    words = re.findall(r"[a-z0-9]+", description.lower())
    scores = {
        key: sum(1 for word in words for hint in hints if word.startswith(hint))
        for key, hints in TEMPLATE_HINTS.items()
    }
    matched = sorted((k for k, s in scores.items() if s > 0), key=lambda k: -scores[k])
    return matched[:3] or ["work"]


def _from_templates(description: str, today: date, note: str) -> DescribeResult:
    focus = match_templates(description)
    built = compose({"focus": focus}, today)
    labels = ", ".join(BLUEPRINTS[key].label for key in focus)
    return DescribeResult(spec=built.spec, items=built.items, source="template",
                          notes=[note, f"Templates used: {labels}."])


def _usable_items(spec: Spec, items: list[StarterItem]) -> tuple[list[StarterItem], int]:
    """Drops starter items that don't fit the spec, and links to anything dropped."""
    kept = items
    while True:
        bad = starter_item_errors(spec, kept)
        if not bad:
            return kept, len(items) - len(kept)
        kept = [i for i in kept if i.ref not in bad]


# --- Changing -------------------------------------------------------------------------------------


def change(spec: Spec, instruction: str, llm: LLM | None) -> ChangeResult:
    """The app after a change someone asked for in their own words."""
    if llm is None:
        raise ArchitectError(
            "The AI is off, so changes by description aren't available. "
            "You can still edit by hand.",
            status=503,
        )
    task = _change_task(spec, instruction)
    problems: str | None = None
    for _ in range(ATTEMPTS):
        try:
            reply = llm.generate_json(system_rules(), _with_problems(task, problems))
        except LLMError as error:
            raise ArchitectError(str(error), status=503) from error
        try:
            data = _object(reply)
            changed = Spec.model_validate(sanitize_spec(data["spec"]))
            summary = str(data.get("summary") or "Updated your workspace.").strip()[:300]
        except (KeyError, TypeError, ValueError, ValidationError) as error:
            problems = _explain(error)
            continue
        removed = [t.key for t in spec.types if changed.object_type(t.key) is None]
        dropped_pages = [p.title for p in spec.pages
                         if p.key not in {q.key for q in changed.pages}]
        if (removed or dropped_pages) and not asks_to_remove(instruction):
            # Never let a request like "add a gym tracker" wipe out the existing app.
            problems = (
                f"You removed parts of their app they did not ask to remove "
                f"(types: {removed or 'none'}; pages: {dropped_pages or 'none'}). Keep EVERY "
                "existing type, field, view and page exactly as it is, and ADD the new part "
                "alongside, as a new page."
            )
            continue
        return ChangeResult(spec=changed, summary=summary, removed_types=removed)
    raise ArchitectError("The AI's change didn't pass our checks. Try saying it another way.",
                         status=422)


# --- Prompts --------------------------------------------------------------------------------------


@cache
def system_rules() -> str:
    displays = "\n".join(f"  - {d}: {what}. Needs: {needs}." for d, what, needs in DISPLAYS)
    fields = "\n".join(f"  - {t}: {what}" for t, what in FIELD_TYPES)
    styles = ", ".join(f"{k} ({v})" for k, v in STYLES.items())
    motivations = ", ".join(f"{k} ({v})" for k, v in MOTIVATIONS.items())
    return f"""You are the Architect of Second Brain: people describe any app they want in their
own words, and you design it. You design apps as a JSON "spec" of item types with fields, views
that show items, pages that arrange views, optional rules, and a theme. Design exactly what the
person needs, named in their own words. Output JSON only.

Spec rules:
- formatVersion is 2. name: a short name for the app.
- Keys (types, fields, options, views, pages, rules) are snake_case: a lowercase letter, then
  lowercase letters, digits or underscores.
- Every item already has a title. Field keys must not be: title, id, type, data, created_at,
  updated_at, deleted_at, created_by, workspace_id, version, sample.
- Field types:
{fields}
- View displays (query.type is the item type the view shows):
{displays}
- A view: {{"key", "title", "display", "query": {{"type", "where": [conditions], "match": "all",
  "sort": [{{"field", "dir": "asc"|"desc"}}], "limit": null}}, "groupBy", "dateField",
  "fields": [field keys shown on cards or as columns], "options": {{}}}}.
  Condition: {{"field", "op", "value"}}; ops: eq, neq, in, not_in, contains, gt, gte, lt, lte,
  is_empty, is_not_empty. Every field a view mentions must exist on its type (title, created_at
  and updated_at always exist).
- Pages: {{"key", "title", "icon", "blocks": [{{"view", "x", "y", "w", "h"}}]}} on a 12-column
  grid: x + w <= 12, h between 3 and 14, blocks never overlap, a view at most once per page.
  The most important view goes first and large.
- Icons (types and pages) must be one of: {", ".join(ICON_NAMES)}.
- theme: {{"accent": "#rrggbb", "style", "motivation", "density": "compact"|"comfortable"|
  "spacious", "radius": "none"|"sm"|"md"|"lg", "mode": "light"|"dark"|"system"}}.
  style: {styles}. motivation: {motivations}. Use motivation "none" unless they want
  fun, goals, streaks or competition.
- rules (optional) award points when an item reaches a done value: {{"key", "title",
  "when": {{"on": "item.updated", "type", "where": [condition]}},
  "then": [{{"do": "award", "args": {{"points": 10}}}}]}}.
- A person's life has many parts (studies, money, reading, fitness, work, family…). Cover
  every part they mention, connected in ONE workspace: when there are two or more parts, the
  first page is "Home" (icon house) showing the most useful view of each part together, then
  one page per part. Link related types with relation fields where it helps.
- Size: up to 10 types, 16 views and 7 pages; fewer when they ask for less."""


@cache
def _example() -> str:
    built = compose({"focus": ["work"], "work_track": ["tasks", "deals"]}, date(2026, 1, 15))
    data = built.model_dump(mode="json")
    data["items"] = data["items"][:6]
    return json.dumps(data, separators=(",", ":"))


def _describe_task(description: str, today: date) -> str:
    return f"""Design a complete app for the person below, plus 6 to 25 realistic starter
items (a few for every part) so it feels lived-in on day one.
Today is {today.isoformat()}; date starter items around today.

Output: {{"spec": <spec>, "items": [{{"ref": "i1", "type": <type key>, "title": "...",
"data": {{<field key>: <value>}}, "links": [{{"kind": <relation field key>, "to": <ref>}}]}}]}}
Item data: option keys for select, lists of option keys for multi_select, YYYY-MM-DD for date,
YYYY-MM-DDTHH:MM for datetime, numbers for number, true/false for checkbox. Relation fields never
go in data; express them as links.

An example of a well-formed answer, for someone else (a freelancer):
{_example()}

The person says:
\"\"\"{description}\"\"\""""


REMOVAL_WORDS = ("remove", "delete", "drop", "get rid", "replace", "instead", "without",
                 "clear", "start over", "only keep", "erase")


def asks_to_remove(instruction: str) -> bool:
    """Whether a request explicitly allows removing existing parts of the app."""
    text = instruction.lower()
    return any(word in text for word in REMOVAL_WORDS)


def _change_task(spec: Spec, instruction: str) -> str:
    current = json.dumps(spec.model_dump(mode="json"), separators=(",", ":"))
    return f"""This is the person's current app:
{current}

They asked for this change:
\"\"\"{instruction}\"\"\"

This is an ADDITION to their existing app unless they explicitly say remove, delete or replace.
Keep EVERY existing type, field, option, view and page, with the same keys, so their data keeps
working. When they mention something new (e.g. "a gym tracker"), add it as a new page with its
own types and views; if the app has several pages, make sure a "Home" page shows the most useful
view of each part. Only remove things they clearly ask to remove.
Output: {{"spec": <the complete updated spec>, "summary": "<one short sentence, in plain words,
saying what changed>"}}"""


def _with_problems(task: str, problems: str | None) -> str:
    if not problems:
        return task
    return f"""{task}

Your previous answer had these problems. Fix all of them and return the complete JSON again:
{problems}"""


# --- Reading replies ------------------------------------------------------------------------------


def _object(reply: str) -> dict:
    data = json.loads(reply)
    if not isinstance(data, dict):
        raise TypeError("The answer must be a JSON object.")
    return data


def sanitize_spec(raw: object) -> object:
    """Repairs harmless slips before validation: unknown icons become none, a bad accent default."""
    if not isinstance(raw, dict):
        return raw
    spec = dict(raw)
    spec["formatVersion"] = 2
    for collection in ("types", "pages"):
        entries = spec.get(collection)
        if isinstance(entries, list):
            spec[collection] = [
                {**e, "icon": e.get("icon") if e.get("icon") in ICON_NAMES else None}
                if isinstance(e, dict) else e
                for e in entries
            ]
    theme = spec.get("theme")
    if isinstance(theme, dict) and not _HEX.match(str(theme.get("accent", ""))):
        spec["theme"] = {**theme, "accent": "#6366f1"}
    return spec


def _explain(error: Exception) -> str:
    if isinstance(error, json.JSONDecodeError):
        return f"The answer was not valid JSON ({error.msg})."
    if isinstance(error, KeyError):
        return f"The answer is missing {error}."
    return str(error)[:3000]
