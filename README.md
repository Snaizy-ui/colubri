# Colubri

A friendly app for learning Python, written entirely in Python. Lessons unlock along the body of Colu, a little snake that grows as you progress.

![Five screens: lesson path, quiz, feedback, playground, profile](docs/screenshots.png)

## Run it

Python 3.11 or later:

```
git clone https://github.com/Snaizy-ui/colubri.git
cd colubri
python -m venv .venv
.venv\Scripts\activate          # macOS and Linux: source .venv/bin/activate
pip install -e .
python -m colubri
```

## What is inside

- **18 lessons and 90 exercises**, from `print` to dictionaries.
- **Four kinds of exercise:** predict the output, fill the gap, reorder the lines, write a program.
- **Real execution:** student programs run, and Python's errors are explained in plain English.
- **Spaced repetition:** mistakes come back after 1, 3, 7, 14 and 30 days.
- **Practice tab:** due reviews, a random mix of finished lessons, and a 60-second challenge.
- **Playground:** a free editor with examples, to try anything.
- **Profile:** streak, record, points, accuracy, a weekly chart, a daily goal and 9 badges.
- **Sound effects**, synthesised by `tools/make_sfx.py` (no outside samples), and a switch to mute them.
- **Dark theme** throughout, with colours named by role (`FOND`, `SURFACE`, `TEXTE`) in `theme.py`.
- **Comfort:** syntax highlighting, combo bonuses, keyboard shortcuts (1 to 4, Enter, Ctrl+Enter).

## How it works

| File | Role |
|---|---|
| `colubri/course.py` | The course, written as Python data |
| `colubri/exercises.py` | Exercise types; expected outputs are computed, never typed by hand |
| `colubri/engine.py` | Grading, points, streak and review schedule; knows nothing about the interface |
| `colubri/runner.py` | Runs a student's program in a separate process |
| `colubri/badges.py` | Badges, derived from progress rather than stored |
| `colubri/theme.py` | Colours, shared widgets and the syntax highlighter |
| `colubri/lesson.py` | One session: lesson, review, practice or challenge |
| `colubri/app.py` | Navigation and the four tabs, built with [Flet](https://flet.dev) |

Design decisions:

- **The course tests itself.** Every exercise is a test: the right answer must pass, a wrong one that also works fails the build, and so does a starter program that is already correct.
- **Student code runs in another process**, stopped after 3 seconds or 20,000 bytes of output. An endless loop never freezes the app.
- **Highlighting uses Python's own tokenizer**, and a test checks that no character is ever lost.
- **Old saves keep working:** new fields have defaults, and a test loads a save from the first version.
- **Saving is atomic.** Progress is written to a temporary file, then swapped in. An unreadable save is set aside, not overwritten.

```
pip install -e ".[dev]"
pytest
```

## Limits

- The runner is not a sandbox: a program has the rights of whoever started the app. Run it on your own computer and do not host it for other people.
- Running programs needs a computer. A phone version would need another way to execute Python.

## Credits

Built by Hugo ([@Snaizy-ui](https://github.com/Snaizy-ui)) with the help of Claude, an AI assistant.

Code: MIT. The Lexend and JetBrains Mono fonts are under the SIL Open Font License (`assets/fonts`).
