"""The app: navigation and the four tabs."""

import asyncio
import math
import os
import random
from datetime import date
from pathlib import Path

import flet as ft
import flet.canvas as cv

from .badges import badges
from .course import COURSE, EXERCISES, LESSONS
from .engine import GOALS, Progress, load, save
from .exercises import Lesson
from .lesson import Run
from .runner import run_student
from .sound import Sounds
from .theme import (
    BACKGROUND,
    BOLD,
    CHILI,
    CREAM,
    DEEP,
    FOREGROUND,
    INK,
    LINE,
    MANGO,
    MANGO_DARK,
    MUTED,
    SELECTED,
    SURFACE,
    TEAL,
    TEAL_DARK,
    TEAL_LIGHT,
    WHITE,
    WIDTH,
    button,
    card,
    chip,
    code_keys,
    editor,
    output_panel,
    text,
    title,
)

ASSETS = Path(__file__).parent.parent / "assets"
SAVE = Path(os.environ.get("COLUBRI_SAVE") or Path.home() / ".colubri" / "progress.json")
DAYS = "MTWTFSS"

EXAMPLES = {
    "Times table": "n = 7\nfor i in range(1, 11):\n    print(f\"{n} x {i} = {n * i}\")",
    "Countdown": "n = 5\nwhile n > 0:\n    print(n)\n    n -= 1\nprint(\"Lift-off!\")",
    "Even or odd": "for n in range(1, 7):\n    if n % 2 == 0:\n        print(n, \"even\")\n"
                   "    else:\n        print(n, \"odd\")",
    "Biggest number": "marks = [12, 17, 9, 15]\nbest = marks[0]\nfor n in marks:\n"
                      "    if n > best:\n        best = n\nprint(best)",
    "Count the letters": "word = \"anaconda\"\ncount = {}\nfor letter in word:\n"
                         "    count[letter] = count.get(letter, 0) + 1\nprint(count)",
}
TABS = [
    (ft.Icons.ROUTE_OUTLINED, ft.Icons.ROUTE_ROUNDED, "Path"),
    (ft.Icons.FITNESS_CENTER_OUTLINED, ft.Icons.FITNESS_CENTER_ROUNDED, "Practice"),
    (ft.Icons.TERMINAL_OUTLINED, ft.Icons.TERMINAL_ROUNDED, "Playground"),
    (ft.Icons.PERSON_OUTLINE_ROUNDED, ft.Icons.PERSON_ROUNDED, "Profile"),
]


class App:
    def __init__(self, page: ft.Page, save_path: Path = SAVE) -> None:
        self.page, self.save_path = page, save_path
        old = save_path.with_name("progression.json")  # name used by the French version
        if old.exists() and not save_path.exists():
            old.rename(save_path)
        self.progress = load(save_path)
        self.keys: dict = {}
        self.sounds = Sounds(page, lambda: self.progress.sound)
        self.tab = 0
        page.title = "Colubri"
        page.padding = 0
        page.theme_mode = ft.ThemeMode.DARK
        page.bgcolor = BACKGROUND
        page.fonts = {"Lexend": "fonts/Lexend-Regular.ttf", BOLD: "fonts/Lexend-Bold.ttf",
                      "JetBrainsMono": "fonts/JetBrainsMono.ttf"}
        page.theme = ft.Theme(font_family="Lexend", color_scheme_seed=TEAL)
        page.on_keyboard_event = self.key
        self.nav = ft.NavigationBar(
            [ft.NavigationBarDestination(icon=a, selected_icon=b, label=c) for a, b, c in TABS],
            bgcolor=SURFACE, indicator_color=SELECTED, on_change=self.switch, height=72,
        )
        if not page.web:
            page.window.width, page.window.height = 440, 900
            page.window.icon = str(ASSETS / ("icon.ico" if os.name == "nt" else "icon.png"))

    def key(self, e: ft.KeyboardEvent) -> None:
        name = ("ctrl+" if e.ctrl or e.meta else "") + e.key
        action = self.keys.get(name)
        if action:
            action()

    def show(self, bg: str, *controls: ft.Control, nav: bool = False) -> None:
        """Replace the screen; the content keeps the width of a phone."""
        self.page.navigation_bar = self.nav if nav else None
        self.page.controls = [ft.Container(
            ft.SafeArea(ft.Container(ft.Column(list(controls), spacing=0, expand=True),
                                     width=WIDTH), expand=True),
            bgcolor=bg, expand=True, alignment=ft.Alignment.TOP_CENTER,
        )]
        self.page.update()

    def switch(self, e) -> None:
        self.tab = e.control.selected_index
        self.sounds.play("tap")
        self.home()

    def home(self) -> None:
        self.keys = {}
        self.nav.selected_index = self.tab
        [self.path_tab, self.practice_tab, self.sandbox_tab, self.profile_tab][self.tab]()

    def play(self, exercises: list[dict], mode: str, lesson: Lesson | None = None) -> None:
        Run(self, list(exercises), mode, lesson).start()

    # ---------------------------------------------------------------- path

    def path_tab(self) -> None:
        p, today = self.progress, date.today()
        done = set(p.done)
        current = next((i for i, x in enumerate(LESSONS) if x.id not in done), len(LESSONS) - 1)
        finished = len(done) >= len(LESSONS)
        streak = p.streak(today)
        goal = min(1, p.today_points(today) / p.goal)
        header = ft.Container(ft.Row([
            title("Colubri", 28, WHITE),
            ft.Row([
                chip(ft.Icons.LOCAL_FIRE_DEPARTMENT_ROUNDED, str(streak), MANGO,
                     f"{streak}-day streak"),
                chip(ft.Icons.STAR_ROUNDED, str(p.points), CREAM, f"{p.points} points"),
                ft.Container(ft.Stack([
                    ft.ProgressRing(value=goal, stroke_width=5, color=MANGO, bgcolor=TEAL_DARK,
                                    width=36, height=36),
                    ft.Container(ft.Icon(ft.Icons.FLAG_ROUNDED, color=WHITE, size=18),
                                 width=36, height=36, alignment=ft.Alignment.CENTER),
                ]), tooltip=f"Daily goal: {p.today_points(today)} / {p.goal} points"),
            ], spacing=8),
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            padding=ft.Padding.only(left=24, right=20, top=18, bottom=10))

        self.lesson_title = title("", 18)
        self.lesson_meta = text("", 14)
        self.start = button("Start", None)
        bottom = ft.Container(ft.Column([ft.Column([self.lesson_title, self.lesson_meta],
                                                   spacing=2), self.start],
                                        spacing=14, tight=True),
                              bgcolor=SURFACE, padding=24,
                              border_radius=ft.BorderRadius.only(top_left=28, top_right=28))
        self.select(current, current, finished)
        path, y = self.path(current, finished)
        scroller = ft.Column([path], scroll=ft.ScrollMode.HIDDEN, expand=True, width=math.inf,
                             horizontal_alignment=ft.CrossAxisAlignment.CENTER)
        self.show(DEEP, header, scroller, bottom, nav=True)
        self.page.run_task(scroller.scroll_to, offset=max(0, y - 240), duration=0)
        self.keys = {"Enter": lambda: self.start.on_click and self.start.on_click(None)}

    def select(self, index: int, current: int, finished: bool) -> None:
        lesson = LESSONS[index]
        unit = next(n for n, u in enumerate(COURSE, 1) if lesson in u.lessons)
        self.lesson_title.value = lesson.title
        self.lesson_meta.value = f"Unit {unit}, lesson {index + 1} of {len(LESSONS)}"
        again = index < current or finished
        self.start.content.value = "Redo the lesson" if again else "Start"
        self.start.data = (lambda _: self.play(lesson.exercises, "lesson", lesson),
                           *self.start.data[1:])
        self.start.on_click = self.start.data[0]

    def path(self, current: int, finished: bool) -> tuple[ft.Stack, float]:
        """The lesson path: Colu's body grows up to the current lesson."""
        points: list[tuple[float, float]] = []
        tags: list[ft.Control] = []
        y, index, done = 70.0, 0, set(self.progress.done)
        for number, unit in enumerate(COURSE, 1):
            count = sum(x.id in done for x in unit.lessons)
            tags.append(ft.Container(ft.Container(
                ft.Row([ft.Text(f"{number}. {unit.title}", color=WHITE, font_family=BOLD, size=16),
                        ft.Text(f"{count}/{len(unit.lessons)}", color=CREAM, size=14)],
                       spacing=10, tight=True),
                bgcolor=TEAL_DARK, border_radius=18,
                padding=ft.Padding.symmetric(horizontal=18, vertical=8)),
                top=y - 54, left=0, width=390, alignment=ft.Alignment.CENTER))
            y += 46
            for _ in unit.lessons:
                points.append((195 + 105 * math.sin(index * math.pi / 2), y))
                y += 92
                index += 1
            y += 40
        height = y + 10

        def line(a: int, b: int) -> list:
            out: list = []
            for (x0, y0), (x1, y1) in zip(points[a:b], points[a + 1:b + 1], strict=False):
                middle = (y0 + y1) / 2
                out.append(cv.Path.CubicTo(x0, middle, x1, middle, x1, y1))
            return out

        def brush(color: str, width: float, dash: list | None = None) -> ft.Paint:
            return ft.Paint(color=color, stroke_width=width, style=ft.PaintingStyle.STROKE,
                            stroke_cap=ft.StrokeCap.ROUND, stroke_dash_pattern=dash)

        start = [cv.Path.MoveTo(points[0][0], 24), cv.Path.LineTo(*points[0])]
        body = start + line(0, current)
        shapes = [cv.Path([cv.Path.MoveTo(*points[current]), *line(current, len(points) - 1)],
                          brush(TEAL_LIGHT, 6, [2, 14])),
                  cv.Path(body, brush(MANGO_DARK, 56)), cv.Path(body, brush(MANGO, 46))]
        # The stripes on the body, one per finished lesson.
        for x, yy in points[:current]:
            shapes.append(cv.Circle(x, yy, 25, ft.Paint(color=CREAM)))
        drawing = cv.Canvas(shapes, width=390, height=height)

        def node(i: int, x: float, y: float) -> ft.Control:
            def pick(_) -> None:
                self.select(i, current, finished)
                self.page.update()

            name = f"Lesson {i + 1}: {LESSONS[i].title}"
            if i == current and not finished:
                return ft.Container(ft.Image("tete.svg", width=112, height=93,
                                             semantics_label=name),
                                    left=x - 56, top=y - 50, on_click=pick, tooltip=name)
            passed = i < current or finished
            return ft.IconButton(
                icon=ft.Icons.CHECK_ROUNDED if passed else ft.Icons.LOCK_ROUNDED,
                icon_color=INK if passed else "#9CD0D3", icon_size=22,
                bgcolor=CREAM if passed else TEAL_DARK,
                tooltip=name if passed else f"{name} (locked)",
                on_click=pick if passed else None, disabled=not passed,
                width=46, height=46, left=x - 23, top=y - 23,
            )

        nodes = [node(i, x, yy) for i, (x, yy) in enumerate(points)]
        return ft.Stack([drawing, *tags, *nodes], width=390, height=height), points[current][1]

    # ------------------------------------------------------------ practice

    def practice_tab(self) -> None:
        p, today = self.progress, date.today()
        due = [EXERCISES[i] for i in p.due(today) if i in EXERCISES]
        done = [x for x in LESSONS if x.id in set(p.done)]
        learned = [e for x in done for e in x.exercises]
        quick = [e for e in learned or LESSONS[0].exercises if e["type"] in ("predict", "fill")]

        def block(icon, color, head, detail, label, action, enabled=True) -> ft.Container:
            return card(ft.Column([
                ft.Row([ft.Container(ft.Icon(icon, color=WHITE, size=26), bgcolor=color,
                                     width=48, height=48, border_radius=14,
                                     alignment=ft.Alignment.CENTER),
                        ft.Column([title(head, 19), text(detail, 15)], spacing=2, expand=True)],
                       spacing=14),
                button(label, action, enabled=enabled),
            ], spacing=16), padding=20)

        n = len(due)
        self.show(BACKGROUND, ft.Container(ft.Column([
            title("Practice", 30),
            text("Go over your mistakes at the right time, or test your speed.", 16),
            block(ft.Icons.REPLAY_ROUNDED, TEAL, "Reviews",
                  f"{n} exercise{'s' * (n > 1)} to review today." if n
                  else "Nothing to review today. Your mistakes will come back here.",
                  "Review", lambda _: self.play(due, "review"), bool(n)),
            block(ft.Icons.SHUFFLE_ROUNDED, "#7A5AC8", "Free practice",
                  "8 random exercises from the lessons you have finished." if learned
                  else "Finish a first lesson to practise here.",
                  "Practise",
                  lambda _: self.play(random.sample(learned, min(8, len(learned))), "practice"),
                  bool(learned)),
            block(ft.Icons.TIMER_ROUNDED, CHILI, "60-second challenge",
                  f"As many right answers as you can in one minute. Your record: "
                  f"{p.best_challenge}.", "Take the challenge",
                  lambda _: self.play(quick, "challenge")),
        ], spacing=16, scroll=ft.ScrollMode.AUTO), padding=24, expand=True), nav=True)

    # ---------------------------------------------------------- playground

    def sandbox_tab(self) -> None:
        p = self.progress
        state = {"code": p.sandbox or EXAMPLES["Times table"]}

        def changed(value: str) -> None:
            state["code"] = value

        field = editor(state["code"], lambda e: changed(e.control.value), "Write some Python here")
        field.min_lines = 9
        keys = code_keys(field, changed)
        result = ft.Column(spacing=8)
        run_button = button("Run", None, enabled=True)

        async def run(_=None) -> None:
            run_button.content.value = "Running…"
            self.page.update()
            out = await asyncio.to_thread(run_student, state["code"])
            p.sandbox, p.runs = state["code"], p.runs + 1
            save(p, self.save_path)
            result.controls = [text("Output", 15), output_panel(out.out, out.error)]
            run_button.content.value = "Run"
            self.page.update()

        run_button.data = (run, *run_button.data[1:])
        run_button.on_click = run

        def load_example(e) -> None:
            field.value = state["code"] = EXAMPLES[e.control.data]
            result.controls = []
            self.page.update()

        menu = ft.PopupMenuButton(
            icon=ft.Icons.AUTO_STORIES_ROUNDED, icon_color=TEAL, tooltip="Examples",
            items=[ft.PopupMenuItem(content=ft.Text(k), data=k, on_click=load_example)
                   for k in EXAMPLES],
        )
        self.keys = {"ctrl+Enter": lambda: self.page.run_task(run)}
        self.show(BACKGROUND, ft.Container(ft.Column([
            ft.Row([title("Playground", 30), menu],
                   alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            text("Try anything you like. Ctrl+Enter runs the program.", 15),
            field, keys, run_button, result,
        ], spacing=14, scroll=ft.ScrollMode.AUTO), padding=24, expand=True), nav=True)

    # ------------------------------------------------------------- profile

    def profile_tab(self) -> None:
        p, today = self.progress, date.today()
        accuracy = p.accuracy()
        tiles = [
            (ft.Icons.LOCAL_FIRE_DEPARTMENT_ROUNDED, MANGO, str(p.streak(today)), "day streak"),
            (ft.Icons.EMOJI_EVENTS_ROUNDED, TEAL, str(p.best_streak), "days, best"),
            (ft.Icons.STAR_ROUNDED, MANGO_DARK, str(p.points), "points"),
            (ft.Icons.TRACK_CHANGES_ROUNDED, CHILI,
             f"{accuracy}%" if accuracy is not None else "–", "right first time"),
        ]
        grid = ft.ResponsiveRow([
            ft.Container(card(ft.Row([ft.Icon(i, color=c, size=30), ft.Column([
                ft.Text(v, size=22, font_family=BOLD, color=FOREGROUND), text(k, 13)], spacing=0)],
                spacing=12), padding=14), col=6)
            for i, c, v, k in tiles], spacing=10, run_spacing=10)

        week = p.week(today)
        top = max([pts for _, pts in week] + [p.goal])
        bars = ft.Row([
            ft.Column([
                ft.Text(str(pts) if pts else "", size=12, color=MUTED),
                ft.Container(height=max(6, 110 * pts / top), width=26, border_radius=8,
                             bgcolor=MANGO if pts >= p.goal else TEAL_LIGHT if pts else LINE,
                             tooltip=f"{pts} points"),
                ft.Text(DAYS[d.weekday()], size=13, color=FOREGROUND if d == today else MUTED,
                        font_family=BOLD if d == today else None),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=4,
                alignment=ft.MainAxisAlignment.END, height=160)
            for d, pts in week], alignment=ft.MainAxisAlignment.SPACE_AROUND)

        def set_sound(e) -> None:
            p.sound = e.control.value
            save(p, self.save_path)
            self.sounds.play("correct")

        def set_goal(e) -> None:
            p.goal = int(next(iter(e.control.selected)))
            save(p, self.save_path)
            self.profile_tab()

        goal = card(ft.Column([
            ft.Row([title("This week", 19),
                    text(f"Goal: {p.goal} points a day", 14)],
                   alignment=ft.MainAxisAlignment.SPACE_BETWEEN, wrap=True),
            bars,
            ft.SegmentedButton(
                segments=[ft.Segment(value=str(g), label=ft.Text(f"{g} points")) for g in GOALS],
                selected=[str(p.goal)], on_change=set_goal, show_selected_icon=False,
            ),
        ], spacing=14, horizontal_alignment=ft.CrossAxisAlignment.STRETCH))

        badge_tiles = ft.ResponsiveRow([
            ft.Container(ft.Column([
                ft.Container(ft.Icon(ft.Icons.WORKSPACE_PREMIUM_ROUNDED if b.earned
                                     else ft.Icons.LOCK_OUTLINE_ROUNDED,
                                     color=WHITE if b.earned else MUTED, size=30),
                             bgcolor=TEAL if b.earned else LINE, width=60, height=60,
                             border_radius=30, alignment=ft.Alignment.CENTER),
                ft.Text(b.title, size=13, font_family=BOLD, color=FOREGROUND if b.earned else MUTED,
                        text_align=ft.TextAlign.CENTER),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=6),
                col=4, tooltip=b.detail, padding=6)
            for b in badges(p)], run_spacing=8)
        earned = sum(b.earned for b in badges(p))

        def reset(_) -> None:
            def confirm(_) -> None:
                self.page.pop_dialog()
                self.progress = Progress(sound=self.progress.sound)
                save(self.progress, self.save_path)
                self.profile_tab()

            self.page.show_dialog(ft.AlertDialog(
                title=ft.Text("Erase everything?"),
                content=ft.Text("Your lessons, points, streak and badges will be "
                                "deleted. This cannot be undone."),
                actions=[ft.TextButton("Cancel", on_click=lambda _: self.page.pop_dialog()),
                         ft.TextButton(content=ft.Text("Erase everything", color=CHILI),
                                       on_click=confirm)],
            ))

        done = len(p.done)
        self.show(BACKGROUND, ft.Container(ft.Column([
            ft.Row([ft.Container(ft.Image("tete.svg", width=60, height=50), bgcolor=MANGO,
                                 width=76, height=76, border_radius=38,
                                 alignment=ft.Alignment.CENTER),
                    ft.Column([title("Your profile", 28),
                               text(f"{done} of {len(LESSONS)} lessons finished", 15)],
                              spacing=2)], spacing=16),
            ft.ProgressBar(value=done / len(LESSONS), bar_height=10, border_radius=5,
                           color=MANGO, bgcolor=LINE),
            grid, goal,
            ft.Row([title("Badges", 19), text(f"{earned} of {len(badges(p))}", 14)],
                   alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            card(badge_tiles, padding=12),
            card(ft.Switch(label="Sound effects", value=p.sound, on_change=set_sound,
                           active_color=TEAL, label_text_style=ft.TextStyle(color=FOREGROUND)),
                 padding=ft.Padding.symmetric(horizontal=16, vertical=8)),
            ft.TextButton(content=ft.Text("Reset my progress", color=CHILI),
                          on_click=reset),
        ], spacing=16, scroll=ft.ScrollMode.AUTO), padding=24, expand=True), nav=True)


async def main(page: ft.Page) -> None:
    App(page).home()


def launch() -> None:
    ft.run(main, assets_dir=str(ASSETS))
