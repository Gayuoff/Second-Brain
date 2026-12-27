from datetime import date

from fastapi import APIRouter, HTTPException

from app.blueprints.base import Interview
from app.blueprints.composer import BuildRequest, BuildResult, CompositionError, compose
from app.blueprints.interview import interview

router = APIRouter(prefix="/api/onboarding", tags=["onboarding"])


@router.get("/interview")
def get_interview() -> Interview:
    """The first-run questions, in order. Questions with `showIf` depend on earlier answers."""
    return interview()


@router.post("/build")
def build_workspace(request: BuildRequest) -> BuildResult:
    """A complete, validated workspace (spec and starter items) for a set of answers."""
    try:
        return compose(request.answers, request.today or date.today())
    except CompositionError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
