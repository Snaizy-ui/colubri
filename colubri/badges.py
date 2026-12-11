"""Badges are worked out from progress, so nothing extra is saved."""

from dataclasses import dataclass

from .course import COURSE, LESSONS
from .engine import Progress


@dataclass(frozen=True)
class Badge:
    title: str
    detail: str
    earned: bool


def badges(p: Progress) -> list[Badge]:
    done = set(p.done)
    units = sum(all(x.id in done for x in u.lessons) for u in COURSE)
    rules = [
        ("First steps", "Finish a lesson", len(done) >= 1),
        ("Unit done", "Finish a whole unit", units >= 1),
        ("Flawless", "Finish a lesson without a mistake", p.perfect >= 1),
        ("Three days", "A 3-day streak", p.best_streak >= 3),
        ("One week", "A 7-day streak", p.best_streak >= 7),
        ("Lightning", "10 right answers in the challenge", p.best_challenge >= 10),
        ("Tinkerer", "Run 10 programs in the playground", p.runs >= 10),
        ("A thousand points", "Earn 1,000 points", p.points >= 1000),
        ("Graduate", "Finish the whole course", len(done) >= len(LESSONS)),
    ]
    return [Badge(*r) for r in rules]
