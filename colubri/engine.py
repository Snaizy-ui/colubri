"""The rules of the app, with no interface: grading, points and reviews."""

import json
import os
from dataclasses import asdict, dataclass, field
from datetime import date, timedelta
from pathlib import Path

from .runner import Result, run_student

# A mistake comes back the next day, then later and later while it is answered right.
INTERVALS = (1, 3, 7, 14, 30)
POINTS = 10
COMBO = 5  # a bonus for every 5 right answers in a row
GOALS = (20, 50, 100)


@dataclass
class Review:
    step: int
    due: str  # ISO date: compares and saves as it is


@dataclass
class Progress:
    done: list[str] = field(default_factory=list)
    points: int = 0
    streak_days: int = 0
    last_day: str = ""
    reviews: dict[str, Review] = field(default_factory=dict)
    history: dict[str, int] = field(default_factory=dict)  # day -> points earned
    answered: int = 0
    first_right: int = 0
    perfect: int = 0  # lessons without a single mistake
    best_streak: int = 0
    best_challenge: int = 0
    runs: int = 0  # programs run in the playground
    goal: int = 50
    sound: bool = True
    sandbox: str = ""

    def gain(self, points: int, today: date) -> None:
        self.points += points
        day = today.isoformat()
        self.history[day] = self.history.get(day, 0) + points

    def today_points(self, today: date) -> int:
        return self.history.get(today.isoformat(), 0)

    def week(self, today: date) -> list[tuple[date, int]]:
        days = [today - timedelta(days=n) for n in range(6, -1, -1)]
        return [(d, self.history.get(d.isoformat(), 0)) for d in days]

    def accuracy(self) -> int | None:
        return round(100 * self.first_right / self.answered) if self.answered else None

    def streak(self, today: date) -> int:
        """The current streak; it survives until the end of the next day."""
        alive = self.last_day >= (today - timedelta(days=1)).isoformat()
        return self.streak_days if alive else 0

    def due(self, today: date) -> list[str]:
        return [i for i, r in self.reviews.items() if r.due <= today.isoformat()]

    def record(self, exercise: str, right: bool, today: date) -> None:
        """Record the first answer given to an exercise during a session."""
        review = self.reviews.get(exercise)
        self.answered += 1
        if right:
            self.first_right += 1
            self.gain(POINTS, today)
            if review is None or review.due > today.isoformat():
                return
            step = review.step + 1
            if step == len(INTERVALS):
                del self.reviews[exercise]
                return
        else:
            step = 0
        due = today + timedelta(days=INTERVALS[step])
        self.reviews[exercise] = Review(step, due.isoformat())

    def finish(self, lesson: str | None, today: date, perfect: bool = False) -> None:
        """End a session; `lesson` is None for a review or free practice."""
        if lesson and lesson not in self.done:
            self.done.append(lesson)
        self.perfect += perfect
        if self.last_day != today.isoformat():
            self.streak_days = self.streak(today) + 1
            self.last_day = today.isoformat()
            self.best_streak = max(self.best_streak, self.streak_days)


def load(path: Path) -> Progress:
    try:
        data = json.loads(path.read_text("utf-8"))
        data["reviews"] = {k: Review(**v) for k, v in data["reviews"].items()}
        return Progress(**data)  # fields added since then take their default value
    except FileNotFoundError:
        return Progress()
    except (ValueError, TypeError, KeyError, AttributeError):
        path.replace(path.with_suffix(".unreadable"))  # kept so it can be repaired
        return Progress()


def save(progress: Progress, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    draft = path.with_suffix(".tmp")
    draft.write_text(json.dumps(asdict(progress)), "utf-8")
    os.replace(draft, path)  # never a half-written file


@dataclass
class Grade:
    right: bool
    result: Result | None = None
    missing: str = ""


def grade(exercise: dict, answer: str) -> Grade:
    if exercise["type"] in ("predict", "fill"):
        return Grade(answer == exercise["answer"])
    for word in exercise.get("must", ()):
        if word not in answer:
            return Grade(False, missing=word)
    result = run_student(answer)
    return Grade(not result.error and result.out == exercise["out"], result)
