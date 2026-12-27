"""The blueprint catalogue, in the order the interview offers them."""

from app.blueprints.base import Blueprint
from app.blueprints.catalog import care, fitness, kids, reader, student, work

BLUEPRINTS: dict[str, Blueprint] = {
    bp.key: bp
    for bp in (
        reader.BLUEPRINT,
        student.BLUEPRINT,
        fitness.BLUEPRINT,
        kids.BLUEPRINT,
        care.BLUEPRINT,
        work.BLUEPRINT,
    )
}
