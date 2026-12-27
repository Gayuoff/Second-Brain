"""Every way someone can answer the interview must produce a valid, lived-in workspace."""

from datetime import date
from itertools import combinations

import pytest
from fastapi.testclient import TestClient

from app.blueprints.catalog import BLUEPRINTS
from app.blueprints.composer import CompositionError, compose
from app.blueprints.interview import interview
from app.domain.spec import Motivation, Spec, Style
from app.main import app

TODAY = date(2026, 10, 18)
KEYS = list(BLUEPRINTS)


def build(**answers):
    return compose(answers, TODAY)


# --- Interview ------------------------------------------------------------------------------------


def test_interview_questions_are_well_formed():
    questions = interview().questions
    keys = [q.key for q in questions]
    assert len(keys) == len(set(keys))
    assert keys[0] == "focus" and keys[-3:] == ["style", "motivation", "name"]
    seen: dict[str, set[str]] = {}
    for q in questions:
        if q.show_if:
            assert q.show_if.question in seen, f"{q.key} depends on a later question"
            assert q.show_if.includes in seen[q.show_if.question]
        if q.kind in ("single", "multi", "style", "motivation"):
            assert q.choices, q.key
        seen[q.key] = {c.key for c in q.choices}


def test_every_blueprint_question_is_asked_only_for_that_blueprint():
    for blueprint in BLUEPRINTS.values():
        for question in blueprint.questions:
            assert question.show_if is not None
            assert (question.show_if.question, question.show_if.includes) == ("focus",
                                                                               blueprint.key)


def test_style_and_motivation_choices_match_the_spec():
    by_key = {q.key: q for q in interview().questions}
    assert [c.key for c in by_key["style"].choices] == [s.value for s in Style]
    assert [c.key for c in by_key["motivation"].choices] == [m.value for m in Motivation]


# --- Composition ----------------------------------------------------------------------------------

SUBSETS = [list(c) for n in range(1, len(KEYS) + 1) for c in combinations(KEYS, n)]


@pytest.mark.parametrize("motivation", [m.value for m in Motivation])
def test_every_combination_of_blueprints_builds_a_valid_workspace(motivation):
    for focus in SUBSETS:
        result = build(focus=focus, motivation=motivation)
        assert result.items, focus
        assert len({i.ref for i in result.items}) == len(result.items)


def _branches():
    for blueprint in BLUEPRINTS.values():
        for question in blueprint.questions:
            keys = [c.key for c in question.choices]
            options = [[k] for k in keys] + ([keys] if question.kind == "multi" else [])
            for answer in options:
                value = answer if question.kind == "multi" else answer[0]
                yield blueprint.key, question.key, value


@pytest.mark.parametrize(("blueprint", "question", "answer"), list(_branches()))
def test_every_answer_branch_builds(blueprint, question, answer):
    build(focus=[blueprint], **{question: answer})


@pytest.mark.parametrize("style", [s.value for s in Style])
def test_every_style_with_everything_chosen(style):
    spec = build(focus=KEYS, style=style, motivation="gamified").spec
    assert spec.theme.style == style
    assert spec.theme.mode == ("dark" if style == "arcade" else "system")


def test_nothing_chosen_is_a_friendly_error():
    with pytest.raises(CompositionError, match="Pick at least one"):
        build(focus=[])
    with pytest.raises(CompositionError):
        build(focus=["astronaut"])


def test_one_blueprint_gets_its_own_page_and_name():
    spec = build(focus=["reader"]).spec
    assert [p.key for p in spec.pages] == ["library"]
    assert spec.name == "My Library"
    assert spec.theme.style == "library"


def test_several_blueprints_get_a_home_page_first():
    spec = build(focus=["student", "fitness"], name="  Maya's brain ").spec
    assert [p.key for p in spec.pages] == ["home", "study", "training"]
    assert spec.name == "Maya's brain"
    home = {b.view for b in spec.pages[0].blocks}
    assert {"exam_countdown", "this_week"} <= home


def test_motivation_adds_progress_and_xp_only_when_wanted():
    calm = build(focus=["kids"], motivation="none").spec
    assert calm.rules == [] and not any(v.display == "progress" for v in calm.views)

    gentle = build(focus=["kids"], motivation="gentle").spec
    assert gentle.rules == []
    assert gentle.pages[0].blocks[0].view == "kids_progress"

    game = build(focus=["kids"], motivation="gamified").spec
    assert [r.key for r in game.rules] == ["kids_xp"]
    assert game.rules[0].when.where[0].value == "done"


def test_reader_follows_reading_habits():
    just_reading = build(focus=["reader"], reader_habits=["just_read"]).spec
    assert [t.key for t in just_reading.types] == ["book"]

    thinker = build(focus=["reader"], reader_habits=["thoughts"]).spec
    assert {t.key for t in thinker.types} == {"book", "highlight", "book_note"}
    highlight = thinker.object_type("highlight")
    assert highlight is not None and highlight.field_type("thought") == "long_text"
    shelf = thinker.view("bookshelf")
    assert shelf is not None and shelf.display == "shelf"


def test_student_exam_dates_follow_the_answer():
    items = build(focus=["student"], student_exams="soon").items
    exams = sorted(i.data["date"] for i in items if i.type == "exam")
    assert exams[0] == "2026-10-28"


def test_care_is_calm_and_spacious():
    result = build(focus=["care"], care_for="someone")
    assert result.spec.theme.density == "spacious"
    assert result.spec.name == "Family Care"
    without_medicines = build(focus=["care"], care_needs=["contacts"], motivation="gamified")
    assert without_medicines.spec.rules == []


# --- Spec format upgrade --------------------------------------------------------------------


def test_format_1_specs_upgrade_tone_to_style():
    raw = build(focus=["reader"]).spec.model_dump(mode="json")
    raw["formatVersion"] = 1
    raw["theme"].pop("style")
    raw["theme"].pop("motivation")
    raw["theme"]["tone"] = "playful"
    upgraded = Spec.model_validate(raw)
    assert upgraded.format_version == 2
    assert upgraded.theme.style == "playful"
    assert upgraded.theme.motivation == "none"


# --- API ------------------------------------------------------------------------------------------


def test_api_serves_the_interview_and_builds():
    client = TestClient(app)
    questions = client.get("/api/onboarding/interview").json()["questions"]
    assert questions[0]["key"] == "focus"
    assert any(q.get("showIf") for q in questions)

    response = client.post("/api/onboarding/build", json={
        "answers": {"focus": ["reader", "student"], "motivation": "gentle"},
        "today": "2026-10-18",
    })
    assert response.status_code == 200
    body = response.json()
    assert body["spec"]["formatVersion"] == 2
    assert body["spec"]["pages"][0]["key"] == "home"
    assert all("ref" in item for item in body["items"])

    assert client.post("/api/onboarding/build", json={"answers": {}}).status_code == 422
