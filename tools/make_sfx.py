"""Synthesise Colubri's sound effects: `python tools/make_sfx.py`.

Everything is computed here, with no outside samples, so there are no rights issues.
"""

import math
import random
import struct
import wave
from pathlib import Path

RATE = 44_100
OUT = Path(__file__).parent.parent / "assets" / "sfx"


def note(name: str) -> float:
    names = {"C": -9, "D": -7, "E": -5, "F": -4, "G": -2, "A": 0, "B": 2}
    return 440 * 2 ** ((names[name[0]] + 12 * (int(name[-1]) - 4)) / 12)


def bell(freq: float, length: float, decay: float = 6, bright: float = 0.35) -> list[float]:
    """A little bell: a fundamental and two partials that fade faster."""
    out = []
    for i in range(int(RATE * length)):
        t = i / RATE
        attack = min(1, t / 0.004)
        v = math.sin(2 * math.pi * freq * t) * math.exp(-decay * t)
        v += bright * math.sin(2 * math.pi * freq * 2.01 * t) * math.exp(-decay * 2 * t)
        v += bright / 3 * math.sin(2 * math.pi * freq * 3.98 * t) * math.exp(-decay * 3 * t)
        out.append(attack * v)
    return out


def soft(freq_from: float, freq_to: float, length: float) -> list[float]:
    """A low, round falling tone: says "wrong" without being harsh."""
    out, phase = [], 0.0
    for i in range(int(RATE * length)):
        t = i / RATE
        freq = freq_from + (freq_to - freq_from) * min(1, t / length)
        phase += 2 * math.pi * freq / RATE
        envelope = min(1, t / 0.01) * math.exp(-5 * t)
        out.append(envelope * (math.sin(phase) + 0.25 * math.sin(3 * phase)))
    return out


def mix(*parts: tuple[float, list[float]], gain: float = 1) -> list[float]:
    """Layer sounds; each part starts at its own time (in seconds)."""
    length = max(int(start * RATE) + len(s) for start, s in parts)
    out = [0.0] * length
    for start, s in parts:
        offset = int(start * RATE)
        for i, v in enumerate(s):
            out[offset + i] += v
    peak = max(abs(v) for v in out) or 1
    return [gain * v / peak for v in out]


def click() -> list[float]:
    rng = random.Random(1)
    out = []
    for i in range(int(RATE * 0.03)):
        t = i / RATE
        noise = 0.3 * rng.uniform(-1, 1)
        out.append(math.exp(-180 * t) * (math.sin(2 * math.pi * 1800 * t) + noise))
    return out


SOUNDS = {
    "tap": lambda: mix((0, click()), gain=0.35),
    "correct": lambda: mix((0, bell(note("E6"), 0.5)), (0.09, bell(note("B6"), 0.7)), gain=0.6),
    "wrong": lambda: mix((0, soft(note("A3"), note("F3"), 0.18)),
                         (0.16, soft(note("F3"), note("D3"), 0.32)), gain=0.55),
    "combo": lambda: mix(*[(0.06 * i, bell(note(n), 0.5, 8)) for i, n in
                           enumerate(["E6", "G6", "B6", "E7"])], gain=0.55),
    "complete": lambda: mix(*[(0.11 * i, bell(note(n), 1.2, 3, 0.5)) for i, n in
                              enumerate(["C5", "E5", "G5"])],
                            (0.33, bell(note("C6"), 1.5, 2.5, 0.5)),
                            (0.33, bell(note("E6"), 1.5, 2.5, 0.3)), gain=0.6),
    "badge": lambda: mix(*[(0.05 * i, bell(note(n), 0.9, 5, 0.6)) for i, n in
                           enumerate(["G5", "C6", "E6", "G6", "C7"])], gain=0.55),
    "tick": lambda: mix((0, bell(note("A5"), 0.08, 40, 0.1)), gain=0.3),
}


def write(name: str, samples: list[float]) -> None:
    with wave.open(str(OUT / f"{name}.wav"), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(b"".join(struct.pack("<h", round(v * 32767)) for v in samples))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, make in SOUNDS.items():
        write(name, make())
        print(name)
