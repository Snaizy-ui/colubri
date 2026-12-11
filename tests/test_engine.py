from datetime import date, timedelta

from colubri.engine import Progress, grade, load, save
from colubri.runner import MAX_OUTPUT, run_student

D = date(2026, 12, 30)


def day(n):
    return D + timedelta(days=n)


def test_mistakes_come_back_later_and_later():
    p = Progress()
    p.record("x", False, D)
    assert p.due(D) == [] and p.due(day(1)) == ["x"]
    p.record("x", True, day(1))
    assert p.due(day(3)) == [] and p.due(day(4)) == ["x"]
    p.record("x", False, day(4))  # forgotten: back to one day
    assert p.due(day(5)) == ["x"]


def test_exercise_is_learned_after_every_interval():
    p = Progress()
    p.record("x", False, D)
    for _ in range(5):
        p.record("x", True, date.fromisoformat(p.reviews["x"].due))
    assert p.reviews == {}


def test_early_success_does_not_skip_a_review():
    p = Progress()
    p.record("x", False, D)
    p.record("x", True, D)
    assert p.due(day(1)) == ["x"]


def test_streak_across_new_year():
    p = Progress()
    for n in (0, 0, 1, 2):
        p.finish(None, day(n))
    assert p.streak(day(2)) == 3 and p.streak(day(3)) == 3
    assert p.streak(day(4)) == 0
    p.finish(None, day(4))
    assert p.streak(day(4)) == 1


def test_lesson_is_counted_once():
    p = Progress()
    p.finish("1-1", D)
    p.finish("1-1", D)
    assert p.done == ["1-1"]


def test_save_and_load(tmp_path):
    path = tmp_path / "new" / "p.json"
    p = Progress()
    p.record("x", False, D)
    p.finish("1-1", D)
    save(p, path)
    assert load(path) == p


def test_damaged_file_is_set_aside(tmp_path):
    path = tmp_path / "p.json"
    for bad in ("{", "[]", '{"reviews": {"x": 1}}', '{"reviews": {}, "inconnu": 1}'):
        path.write_text(bad)
        assert load(path) == Progress()
        assert (tmp_path / "p.unreadable").read_text() == bad


def test_runner_output_and_accents():
    assert run_student('print("café 🐍")').out == "café 🐍"


def test_runner_explains_errors():
    error = run_student("print(1)\nprint(x)").error
    assert "This name doesn't exist" in error and "NameError" in error


def test_runner_stops_endless_programs():
    assert "never stops" in run_student("while True: pass", timeout=0.5).error
    flood = run_student("while True: print('a' * 1000)")
    assert "too much" in flood.error and len(flood.out) <= MAX_OUTPUT


def test_required_word():
    e = {"type": "write", "must": ["for"], "out": "1"}
    assert grade(e, "print(1)").missing == "for"


def test_old_save_still_loads(tmp_path):
    path = tmp_path / "p.json"
    path.write_text('{"done": ["1-1"], "points": 30, "streak_days": 2, "last_day": "2026-12-10",'
                    ' "reviews": {"1-1-1": {"step": 0, "due": "2026-12-11"}}}')
    p = load(path)
    assert p.done == ["1-1"] and p.points == 30 and p.goal == 50 and p.history == {}


def test_points_by_day_and_accuracy():
    p = Progress()
    assert p.accuracy() is None
    p.record("a", True, D)
    p.record("b", False, D)
    p.gain(5, day(1))
    assert p.today_points(D) == 10 and p.accuracy() == 50
    assert [pts for _, pts in p.week(day(1))] == [0, 0, 0, 0, 0, 10, 5]


def test_best_streak_is_kept():
    p = Progress()
    for n in (0, 1, 2, 5):
        p.finish(None, day(n))
    assert p.streak(day(5)) == 1 and p.best_streak == 3
