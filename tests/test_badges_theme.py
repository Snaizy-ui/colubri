from colubri.badges import badges
from colubri.course import COURSE, EXERCISES, LESSONS
from colubri.engine import Progress
from colubri.theme import spans


def earned(p):
    return {b.title for b in badges(p) if b.earned}


def test_badges_follow_progress():
    p = Progress()
    assert earned(p) == set()
    p.done = [x.id for x in COURSE[0].lessons]
    assert earned(p) == {"First steps", "Unit done"}
    p.done = [x.id for x in LESSONS]
    assert "Graduate" in earned(p)


def test_highlighting_keeps_every_character():
    codes = [x.example for x in LESSONS] + ["if x\n  'abc", 'print(f"{a}")  # ok']
    for e in EXERCISES.values():
        codes.append(e.get("code") or e.get("solution") or "\n".join(e.get("lines", [])))
    for code in codes:
        assert "".join(s.text for s in spans(code)) == code


def test_keywords_are_coloured():
    colours = {s.text: s.style and s.style.color for s in spans("for i in range(3):")}
    assert colours["for"] and colours["range"] and not colours.get("i")


def test_every_sound_exists_and_is_short():
    import wave
    from pathlib import Path

    from colubri.sound import NAMES

    for name in NAMES:
        with wave.open(str(Path("assets/sfx") / f"{name}.wav")) as f:
            assert f.getnframes() / f.getframerate() < 2
