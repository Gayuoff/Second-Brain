"""The first-run interview: what's on your plate, follow-ups per choice, then look and motivation.

Rule-based today. Later the Architect AI makes it conversational, through the same answers.
"""

from functools import cache

from app.blueprints.base import Choice, Interview, Question
from app.blueprints.catalog import BLUEPRINTS

STYLE_CHOICES = [
    Choice(key="minimal", label="Minimal", icon="layout-dashboard",
           description="Clean and focused"),
    Choice(key="library", label="Library", icon="library",
           description="Warm, like paper and books"),
    Choice(key="playful", label="Playful", icon="sparkles", description="Bright and friendly"),
    Choice(key="arcade", label="Arcade", icon="gamepad-2", description="Bold, like a game"),
]

MOTIVATION_CHOICES = [
    Choice(key="none", label="Just let me work", icon="list-checks",
           description="No scores, no streaks"),
    Choice(key="gentle", label="Gentle progress", icon="chart-pie",
           description="Progress rings and streaks"),
    Choice(key="gamified", label="Full game mode", icon="trophy",
           description="XP, levels, quests and badges"),
    Choice(key="competitive", label="Compete with friends", icon="flame",
           description="Challenges and leaderboards"),
]


@cache
def interview() -> Interview:
    questions = [
        Question(
            key="focus",
            prompt="What's on your plate right now?",
            help="Pick everything that applies. You'll get a space for each.",
            kind="multi",
            choices=[
                Choice(key=bp.key, label=bp.label, icon=bp.icon, description=bp.description)
                for bp in BLUEPRINTS.values()
            ],
        )
    ]
    for blueprint in BLUEPRINTS.values():
        questions.extend(blueprint.questions)
    questions += [
        Question(key="style", prompt="Pick a look", help="You can change it any time.",
                 kind="style", choices=STYLE_CHOICES),
        Question(key="motivation", prompt="What keeps you going?", kind="motivation",
                 choices=MOTIVATION_CHOICES),
        Question(key="name", prompt="Name your space", help="Optional.", kind="text",
                 required=False),
    ]
    return Interview(questions=questions)
