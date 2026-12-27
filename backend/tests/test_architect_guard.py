"""The Architect must never let "add X" wipe out the existing app."""

import json
from datetime import date

import pytest

from app.ai.architect import ArchitectError, asks_to_remove, change
from app.blueprints.composer import compose

BAKERY = compose({"focus": ["work"], "work_track": ["tasks", "deals"]}, date(2026, 10, 18)).spec
GYM_ONLY = compose({"focus": ["fitness"]}, date(2026, 10, 18)).spec


def with_gym_added() -> dict:
    """The bakery app plus a new Training page: what "add a gym tracker" should produce."""
    data = BAKERY.model_dump(mode="json")
    gym = GYM_ONLY.model_dump(mode="json")
    data["types"] += gym["types"]
    data["views"] += gym["views"]
    data["pages"] += gym["pages"]
    return data


class FakeLLM:
    name = "fake"

    def __init__(self, *replies: dict) -> None:
        self.replies = [json.dumps(r) for r in replies]
        self.prompts: list[str] = []

    def generate_json(self, system: str, prompt: str) -> str:
        self.prompts.append(prompt)
        return self.replies.pop(0)


def test_a_reply_that_wipes_the_app_is_rejected_and_redone_as_an_addition():
    llm = FakeLLM(
        {"spec": GYM_ONLY.model_dump(mode="json"), "summary": "Built a gym app."},
        {"spec": with_gym_added(), "summary": "Added a gym tracker page."},
    )
    result = change(BAKERY, "add a gym tracker", llm)
    assert result.summary == "Added a gym tracker page."
    assert result.removed_types == []
    assert {t.key for t in BAKERY.types} <= {t.key for t in result.spec.types}
    assert "You removed parts of their app" in llm.prompts[1]


def test_it_gives_up_rather_than_wipe_the_app():
    wipe = {"spec": GYM_ONLY.model_dump(mode="json"), "summary": "Built a gym app."}
    with pytest.raises(ArchitectError):
        change(BAKERY, "add a gym tracker", FakeLLM(wipe, wipe))


def test_removal_is_allowed_when_asked_for():
    result = change(BAKERY, "replace everything with a gym tracker",
                    FakeLLM({"spec": GYM_ONLY.model_dump(mode="json"), "summary": "Replaced."}))
    assert set(result.removed_types) == {t.key for t in BAKERY.types}


def test_removal_words():
    assert asks_to_remove("Please delete the invoices page")
    assert asks_to_remove("Replace the board with a table")
    assert not asks_to_remove("add a gym tracker")
    assert not asks_to_remove("make it fun")
