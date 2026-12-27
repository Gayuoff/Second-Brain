"""Turns interview answers into one workspace: merged blueprints, a home page, progress and XP.

Everything the composer returns is validated here (the spec, every starter item, every link), so
a workspace that reaches someone's screen is always valid.
"""

from datetime import date

from app.blueprints.base import (
    Answers,
    Block,
    Fragment,
    StarterItem,
    chosen,
    cond,
    one,
    pack,
    view,
)
from app.blueprints.catalog import BLUEPRINTS
from app.domain.base import DomainModel
from app.domain.item_data import check_item_data
from app.domain.spec import FieldType, Motivation, Spec, Style


class CompositionError(ValueError):
    """The answers can't make a workspace (e.g. nothing chosen). Shown to the person."""


class BuildRequest(DomainModel):
    answers: dict[str, str | list[str]]
    today: date | None = None
    """The person's local date, so starter deadlines land on the right days."""


class BuildResult(DomainModel):
    spec: Spec
    items: list[StarterItem]


STYLE_RADIUS = {"minimal": "md", "library": "md", "playful": "lg", "arcade": "sm"}
PROGRESS_TITLES = {"gentle": "Progress", "gamified": "Level & XP", "competitive": "Challenge"}
XP_PER_COMPLETION = 10


def compose(answers: Answers, today: date) -> BuildResult:
    focus = [key for key in chosen(answers, "focus") if key in BLUEPRINTS]
    if not focus:
        raise CompositionError("Pick at least one thing that's on your plate.")
    blueprints = [BLUEPRINTS[key] for key in focus]
    fragments = [bp.build(answers, today) for bp in blueprints]
    single = len(fragments) == 1

    style = one(answers, "style", [s.value for s in Style], blueprints[0].suggested_style)
    motivation = one(answers, "motivation", [m.value for m in Motivation], "none")

    types = [t for f in fragments for t in f.types]
    views = [v for f in fragments for v in f.views]
    rules: list[dict] = []
    progress: list[str] = []
    if motivation != "none":
        for bp, fragment in zip(blueprints, fragments, strict=True):
            if fragment.done is None:
                continue
            key = f"{bp.key}_progress"
            title = PROGRESS_TITLES[motivation]
            views.append(view(
                key, title if single else f"{title}: {bp.label}", "progress", fragment.done.type,
                options={"metric": "completion", "field": fragment.done.field,
                         "value": fragment.done.value, "motivation": motivation},
            ))
            progress.append(key)
            if motivation in ("gamified", "competitive"):
                rules.append({
                    "key": f"{bp.key}_xp",
                    "title": f"XP for {bp.label.lower()}",
                    "when": {"on": "item.updated", "type": fragment.done.type,
                             "where": [cond(fragment.done.field, "eq", fragment.done.value)]},
                    "then": [{"do": "award", "args": {"points": XP_PER_COMPLETION}}],
                })

    if single:
        fragment = fragments[0]
        pages = [_page(fragment, [(key, 12, 4) for key in progress] + fragment.blocks)]
    else:
        width = max(4, 12 // max(1, len(progress)))
        home: list[Block] = [(key, width, 4) for key in progress]
        home += [(f.home_view, 6, 9) for f in fragments]
        pages = [{"key": "home", "title": "Home", "icon": "house", "blocks": pack(home)}]
        pages += [_page(f, f.blocks) for f in fragments]

    caring = "care" in focus
    theme = {
        "accent": blueprints[0].accent,
        "style": style,
        "motivation": motivation,
        "density": "spacious" if caring else "comfortable",
        "radius": "lg" if caring else STYLE_RADIUS[style],
        "mode": "dark" if style == "arcade" else "system",
    }
    spec = Spec.model_validate({
        "name": _name(answers, fragments),
        "description": "Built for: " + ", ".join(bp.label for bp in blueprints),
        "theme": theme,
        "types": types,
        "views": views,
        "pages": pages,
        "rules": rules,
    })
    items = [item for f in fragments for item in f.items]
    _check_items(spec, items)
    return BuildResult(spec=spec, items=items)


def _page(fragment: Fragment, blocks: list[Block]) -> dict:
    return {"key": fragment.page_key, "title": fragment.page_title, "icon": fragment.page_icon,
            "blocks": pack(blocks)}


def _name(answers: Answers, fragments: list[Fragment]) -> str:
    given = answers.get("name")
    if isinstance(given, str) and given.strip():
        return given.strip()[:120]
    return fragments[0].name if len(fragments) == 1 else "My Second Brain"


def starter_item_errors(spec: Spec, items: list[StarterItem]) -> dict[str, list[str]]:
    """Problems with each starter item (by ref): its data, and every link it makes."""
    by_ref = {item.ref: item for item in items}
    errors: dict[str, list[str]] = {}
    for item in items:
        problems = list(check_item_data(spec, item.type, item.data))
        object_type = spec.object_type(item.type)
        for link in item.links:
            target = by_ref.get(link.to)
            relation = (next((f for f in object_type.fields if f.key == link.kind), None)
                        if object_type else None)
            if target is None:
                problems.append(f"link to unknown item '{link.to}'")
            elif (relation is None or relation.type is not FieldType.RELATION
                  or relation.target_type != target.type):
                problems.append(f"'{link.kind}' can't link to a {target.type}")
        if problems:
            errors[item.ref] = problems
    return errors


def _check_items(spec: Spec, items: list[StarterItem]) -> None:
    """Template starter data must be as valid as anything a person types: a failure is a bug."""
    errors = starter_item_errors(spec, items)
    if errors:
        lines = [f"{ref}: {e}" for ref, problems in errors.items() for e in problems]
        raise RuntimeError("blueprint produced invalid starter data:\n- " + "\n- ".join(lines))
