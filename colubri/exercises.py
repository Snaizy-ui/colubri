"""The kinds of exercise. Every expected answer is worked out by running the code."""

import contextlib
import io
from dataclasses import dataclass, field


def run(code: str) -> str:
    """Output of a course program (our own code, never a student's)."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        exec(code, {"__name__": "__main__"})
    return out.getvalue().rstrip("\n")


def predict(code: str, *wrong: str) -> dict:
    """What will this program show?"""
    return {"type": "predict", "ask": "What does this program show?", "code": code,
            "answer": run(code), "wrong": list(wrong)}


def fill(ask: str, code: str, answer: str, *wrong: str) -> dict:
    """Fill the `___` gap."""
    return {"type": "fill", "ask": ask, "code": code, "answer": answer, "wrong": list(wrong),
            "out": run(code.replace("___", answer))}


def order(ask: str, code: str) -> dict:
    """Put the lines back in order."""
    return {"type": "order", "ask": ask, "lines": code.split("\n"), "out": run(code)}


def write(ask: str, start: str, solution: str, *must: str) -> dict:
    """Write or fix a program. `must`: words the solution has to contain."""
    return {"type": "write", "ask": ask, "start": start, "solution": solution,
            "must": list(must), "out": run(solution)}


@dataclass
class Lesson:
    title: str
    explain: str
    example: str
    exercises: list[dict]
    id: str = field(default="", init=False)


@dataclass
class Unit:
    title: str
    lessons: list[Lesson]
