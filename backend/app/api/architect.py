from datetime import date
from functools import cache
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException

from app.ai.architect import (
    ArchitectError,
    ChangeRequest,
    ChangeResult,
    DescribeRequest,
    DescribeResult,
    change,
    describe,
)
from app.ai.llm import LLM, configured_llm
from app.core.config import get_settings
from app.domain.base import DomainModel

router = APIRouter(prefix="/api/architect", tags=["architect"])


@cache
def get_llm() -> LLM | None:
    """The configured model (overridden in tests). None when no AI is set up."""
    return configured_llm(get_settings())


AI = Annotated[LLM | None, Depends(get_llm)]


class ArchitectStatus(DomainModel):
    available: bool
    """An AI is configured. It may still fail (e.g. no credit); building then uses templates."""
    mode: Literal["api_key", "vertex", "off"]
    model: str | None = None


@router.get("/status")
def status(llm: AI) -> ArchitectStatus:
    if llm is None:
        return ArchitectStatus(available=False, mode="off")
    mode = "vertex" if get_settings().google_genai_use_vertexai else "api_key"
    return ArchitectStatus(available=True, mode=mode, model=llm.name)


@router.post("/build")
def build(request: DescribeRequest, llm: AI) -> DescribeResult:
    """An app for what someone described. Falls back to templates when the AI can't help."""
    return describe(request.description, request.today or date.today(), llm)


@router.post("/change")
def change_workspace(request: ChangeRequest, llm: AI) -> ChangeResult:
    """The app after a change someone asked for in their own words."""
    try:
        return change(request.spec, request.instruction, llm)
    except ArchitectError as error:
        raise HTTPException(status_code=error.status, detail=str(error)) from error
