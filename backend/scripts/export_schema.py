"""Export what the frontend shares with the backend:

- shared/domain.openapi.json: the domain models, input for the frontend's generated types
- shared/examples/*.json: reference specs, validated and in full wire format
- shared/fixtures/*.json: validation cases both validators must agree on, and the interview

Run from backend/:  .venv\\Scripts\\python -m scripts.export_schema
Then from the repo root:  npm run gen:domain
"""

import json
from datetime import date
from pathlib import Path

from pydantic.json_schema import models_json_schema

from app import __version__
from app.blueprints.base import Interview
from app.blueprints.catalog import BLUEPRINTS
from app.blueprints.composer import BuildRequest, BuildResult, compose
from app.blueprints.interview import interview
from app.domain import Actor, Event, Item, Relation, Spec, Workspace
from app.domain.cases import ITEM_CASES, SPEC_CASES, spec_case
from app.domain.examples import STUDENT_SPEC

SHARED = Path(__file__).resolve().parents[2] / "shared"
OUT = SHARED / "domain.openapi.json"
EXAMPLES = {"study_hq": STUDENT_SPEC}
# Realistic interview results, so frontend tests use exactly what the backend builds.
BUILD_EXAMPLES = {
    "build_example": {
        "focus": ["reader", "student"],
        "reader_habits": ["highlight", "thoughts"],
        "student_methods": ["flashcards"],
        "style": "library",
        "motivation": "gamified",
        "name": "Maya's brain",
    },
    "build_fitness": {
        "focus": ["fitness", "care"],
        "care_needs": ["medicines", "appointments", "contacts", "readings"],
        "style": "playful",
        "motivation": "gentle",
    },
}


def build() -> dict:
    _, schema = models_json_schema(
        [
            (m, "serialization")
            for m in (Spec, Item, Relation, Event, Workspace, Actor, Interview, BuildRequest,
                      BuildResult)
        ],
        ref_template="#/components/schemas/{model}",
    )
    return {
        "openapi": "3.1.0",
        "info": {"title": "Second Brain domain", "version": __version__},
        "paths": {},
        "components": {"schemas": schema["$defs"]},
    }


def blueprint_icons() -> list[str]:
    """Every icon a composed workspace can use (pages and item types), for the frontend's check."""
    everything: dict = {"focus": list(BLUEPRINTS), "motivation": "gamified"}
    for blueprint in BLUEPRINTS.values():
        for question in blueprint.questions:
            if question.kind == "multi":
                everything[question.key] = [c.key for c in question.choices]
    icons: set[str] = set()
    for answers in [everything] + [{"focus": [key]} for key in BLUEPRINTS]:
        spec = compose(answers, date(2026, 1, 1)).spec
        icons |= {p.icon for p in spec.pages if p.icon} | {t.icon for t in spec.types if t.icon}
    return sorted(icons)


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {path}")


def main() -> None:
    write_json(OUT, build())
    for name, raw in EXAMPLES.items():
        spec = Spec.model_validate(raw).model_dump(mode="json")
        write_json(SHARED / "examples" / f"{name}.json", spec)
    write_json(
        SHARED / "fixtures" / "spec_cases.json",
        {"cases": [{"name": n, "spec": spec_case(m), "error": e} for n, m, e in SPEC_CASES]},
    )
    write_json(SHARED / "fixtures" / "interview.json", interview().model_dump(mode="json"))
    write_json(SHARED / "fixtures" / "blueprint_icons.json", {"icons": blueprint_icons()})
    for name, answers in BUILD_EXAMPLES.items():
        built = compose(answers, date(2026, 10, 18)).model_dump(mode="json")
        write_json(SHARED / "fixtures" / f"{name}.json", built)
    write_json(
        SHARED / "fixtures" / "item_cases.json",
        {
            "cases": [
                {"name": n, "type": t, "data": d, "error": e} for n, t, d, e in ITEM_CASES
            ]
        },
    )


if __name__ == "__main__":
    main()
