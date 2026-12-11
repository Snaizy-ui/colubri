import pytest

from colubri.course import EXERCISES, LESSONS
from colubri.engine import grade
from colubri.exercises import run


@pytest.mark.parametrize("e", EXERCISES.values(), ids=lambda e: e["id"])
def test_exercise_has_one_good_answer(e):
    if e["type"] in ("predict", "fill"):
        choices = [e["answer"], *e["wrong"]]
        assert len(set(choices)) == len(choices) >= 3
        assert grade(e, e["answer"]).right
    if e["type"] == "fill":
        assert e["code"].count("___") == 1
        for wrong in e["wrong"]:
            try:
                out = run(e["code"].replace("___", wrong))
            except Exception:
                continue
            assert out != e["out"], f"{wrong!r} also works"
    if e["type"] == "order":
        assert len(set(e["lines"])) == len(e["lines"]) >= 2
        assert grade(e, "\n".join(e["lines"])).right
    if e["type"] == "write":
        assert grade(e, e["solution"]).right
        assert not grade(e, e["start"]).right, "the starting code is already right"


@pytest.mark.parametrize("lesson", LESSONS, ids=lambda x: x.id)
def test_examples_run(lesson):
    run(lesson.example)
