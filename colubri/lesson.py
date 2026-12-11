"""One exercise session: a lesson, a review, free practice or the timed challenge."""

import asyncio
import math
import random
import time
from collections import deque
from datetime import date

import flet as ft

from .badges import badges
from .engine import COMBO, Grade, grade, save
from .exercises import Lesson
from .theme import (
    BACKGROUND,
    BOLD,
    CHILI,
    CHILI_DARK,
    CREAM,
    ERROR,
    FOREGROUND,
    LEAF,
    LEAF_DARK,
    LINE,
    MANGO,
    MUTED,
    SURFACE,
    TEAL,
    WHITE,
    button,
    choice,
    code_keys,
    code_panel,
    editor,
    enable,
    output_panel,
    text,
    title,
)

CHALLENGE_SECONDS = 60
CHALLENGE_POINTS = 5


class Run:
    def __init__(self, app, exercises: list[dict], mode: str, lesson: Lesson | None = None):
        self.app, self.page, self.mode, self.lesson = app, app.page, mode, lesson
        self.progress = app.progress
        self.play = app.sounds.play
        self.queue = deque(exercises)
        self.pool = exercises  # the challenge keeps drawing from here
        self.total = len(exercises)
        self.seen: set[str] = set()
        self.first_try = self.combo = self.best_combo = self.earned = self.score = 0
        self.started = time.monotonic()
        self.badges_before = {b.title for b in badges(self.progress) if b.earned}
        self.over = False
        if mode == "challenge":
            random.shuffle(exercises)
            self.page.run_task(self.clock)

    # ------------------------------------------------------------ screens

    def start(self) -> None:
        if self.lesson:
            self.intro()
        else:
            self.next()

    def intro(self) -> None:
        lesson = self.lesson
        self.app.keys = {"Enter": lambda: self.next()}
        self.app.show(
            BACKGROUND,
            self.top_bar(),
            ft.Container(ft.Column([
                title(lesson.title, 30),
                text(lesson.explain, 17, FOREGROUND),
                code_panel(lesson.example),
                ft.Row([ft.Image("colu.svg", width=170, height=170, exclude_from_semantics=True)],
                       alignment=ft.MainAxisAlignment.CENTER),
            ], spacing=20, scroll=ft.ScrollMode.AUTO), padding=24, expand=True),
            ft.Container(button("Let's go", lambda _: self.next()), padding=24),
        )

    def top_bar(self) -> ft.Container:
        if self.mode == "challenge":
            self.timer = ft.Text("1:00", color=FOREGROUND, font_family=BOLD, size=18)
            right = ft.Row([ft.Icon(ft.Icons.TIMER_OUTLINED, color=TEAL), self.timer,
                            ft.Container(width=12),
                            ft.Icon(ft.Icons.BOLT_ROUNDED, color=MANGO),
                            ft.Text(str(self.score), color=FOREGROUND, font_family=BOLD, size=18)],
                           spacing=4, expand=True, alignment=ft.MainAxisAlignment.END)
        else:
            done = 1 - len(self.queue) / self.total if self.total else 0
            right = ft.Stack([
                ft.Container(height=16, border_radius=8, bgcolor=LINE),
                ft.Container(height=16, border_radius=8, bgcolor=MANGO,
                             width=max(16, 340 * done) if done else 0,
                             animate=ft.Animation(400, ft.AnimationCurve.EASE_OUT)),
            ], expand=True)
            self.bar_fill = right.controls[1]
        row = [ft.IconButton(ft.Icons.CLOSE_ROUNDED, icon_color=MUTED, tooltip="Quit",
                             on_click=lambda _: self.quit()), right]
        if self.combo >= 2 and self.mode != "challenge":
            row.append(ft.Row([ft.Icon(ft.Icons.LOCAL_FIRE_DEPARTMENT_ROUNDED, color=MANGO),
                               ft.Text(str(self.combo), color=FOREGROUND, font_family=BOLD)],
                              spacing=2, tight=True, tooltip=f"{self.combo} in a row"))
        middle = ft.CrossAxisAlignment.CENTER
        return ft.Container(ft.Row(row, spacing=12, vertical_alignment=middle),
                            padding=ft.Padding.only(left=12, right=24, top=16))

    def quit(self) -> None:
        self.over = True
        self.app.home()

    def next(self) -> None:
        if self.mode == "challenge" and not self.queue:
            self.queue.extend(random.sample(self.pool, len(self.pool)))
        if not self.queue:
            return self.end()
        e = self.queue[0]
        self.answer = ""
        self.check = button("Check", self.verify, enabled=e["type"] == "write")
        self.bottom = ft.AnimatedSwitcher(
            ft.Container(self.check, padding=24), duration=250,
            transition=ft.AnimatedSwitcherTransition.FADE,
        )
        self.app.keys = {"Enter": lambda: self.check.on_click and self.page.run_task(self.verify)}
        body = {"predict": self.ask_choice, "fill": self.ask_choice,
                "order": self.ask_order, "write": self.ask_code}[e["type"]](e)
        self.body = ft.Container(
            ft.Column([title(e["ask"]), *body], spacing=20, scroll=ft.ScrollMode.AUTO),
            padding=ft.Padding.only(left=24, right=24, top=20), expand=True,
        )
        self.app.show(BACKGROUND, self.top_bar(), self.body, self.bottom)

    def ask_choice(self, e: dict) -> list[ft.Control]:
        options = random.sample([e["answer"], *e["wrong"]], 1 + len(e["wrong"]))
        column = ft.Column(spacing=12)

        def draw() -> None:
            column.controls = [choice(o, lambda _, o=o: pick(o), o == self.answer, str(i))
                               for i, o in enumerate(options, 1)]

        def pick(option: str) -> None:
            self.play("tap")
            self.answer = option
            enable(self.check, True)
            draw()
            self.page.update()

        for i, o in enumerate(options, 1):
            self.app.keys[str(i)] = lambda o=o: pick(o)
        draw()
        return [code_panel(e["code"]), column]

    def ask_order(self, e: dict) -> list[ft.Control]:
        pool = e["lines"][:]
        while pool == e["lines"]:
            random.shuffle(pool)
        placed: list[str] = []
        column = ft.Column(spacing=10)

        def move(line: str, source: list[str], target: list[str]) -> None:
            self.play("tap")
            source.remove(line)
            target.append(line)
            self.answer = "\n".join(placed)
            enable(self.check, not pool)
            draw()
            self.page.update()

        def draw() -> None:
            slots = [choice(t, lambda _, t=t: move(t, placed, pool), True) for t in placed]
            slots += [ft.Container(height=56, border_radius=16, border=ft.Border.all(2, LINE))
                      for _ in pool]
            column.controls = [
                *slots,
                ft.Container(height=6),
                ft.Row([choice(t, lambda _, t=t: move(t, pool, placed)) for t in pool],
                       wrap=True, spacing=10, run_spacing=10),
            ]

        draw()
        return [text("Tap the lines in the right order. Tap them again to take them back.",
                     15), column]

    def ask_code(self, e: dict) -> list[ft.Control]:
        self.answer = e["start"]

        def changed(value: str) -> None:
            self.answer = value

        self.editor = editor(e["start"], lambda ev: changed(ev.control.value))
        keys = code_keys(self.editor, changed)
        self.output = ft.Column(spacing=8)
        goal = ft.Column([text("Expected output", 15),
                          output_panel(e["out"])], spacing=8)
        self.app.keys = {"ctrl+Enter": lambda: self.page.run_task(self.verify)}
        return [goal, self.editor, keys, self.output]

    # --------------------------------------------------------- correction

    async def verify(self, _=None) -> None:
        if self.over or not self.queue:
            return
        e = self.queue[0]
        enable(self.check, False)
        self.body.disabled = True
        self.app.keys = {}
        self.page.update()
        result = await asyncio.to_thread(grade, e, self.answer)
        if self.over:
            return

        today = date.today()
        if self.mode == "challenge":
            if result.right:
                self.score += 1
                self.progress.gain(CHALLENGE_POINTS, today)
                self.earned += CHALLENGE_POINTS
        elif e["id"] not in self.seen:
            self.seen.add(e["id"])
            self.first_try += result.right
            self.progress.record(e["id"], result.right, today)
            self.earned += 10 * result.right
        bonus = ""
        if result.right:
            self.combo += 1
            self.best_combo = max(self.best_combo, self.combo)
            if self.combo % COMBO == 0 and self.mode != "challenge":
                self.progress.gain(COMBO, today)
                self.earned += COMBO
                bonus = f"{self.combo} in a row: +{COMBO} bonus points"
        else:
            self.combo = 0
        save(self.progress, self.app.save_path)

        self.play("wrong" if not result.right else "combo" if bonus else "correct")
        if e["type"] == "write":
            self.show_output(result)
        if result.right:
            self.queue.popleft()
            self.feedback(True, random.choice(["Correct!", "Well done!",
                                               "Perfect!", "Nice one!"]),
                          bonus, "Continue", self.next)
        elif e["type"] == "write":
            self.feedback(False, "Not yet", self.explain(e, result), "Try again", self.retry)
        else:
            self.queue.rotate(-1)  # l'exercice revient plus tard
            if self.mode == "challenge":
                self.queue.popleft()
            self.feedback(False, "Not quite", self.explain(e, result), "Continue",
                          self.next)

    def explain(self, e: dict, result: Grade) -> str:
        if e["type"] == "predict":
            return f"The program shows:\n{e['answer']}"
        if e["type"] == "fill":
            return f"The missing piece was: {e['answer']}"
        if e["type"] == "order":
            return "The right order:\n" + "\n".join(e["lines"])
        if result.missing:
            return f"Use \"{result.missing}\" in your program."
        if result.result and result.result.error:
            return result.result.error.split("\n")[0]
        return "Compare what you get with the expected output."

    def show_output(self, result: Grade) -> None:
        if result.result:
            self.output.controls = [text("Your program shows", 15),
                                    output_panel(result.result.out, result.result.error)]

    def feedback(self, right: bool, head: str, detail: str, label: str, then) -> None:
        color, shade = (LEAF, LEAF_DARK) if right else (CHILI, CHILI_DARK)
        icon = ft.Icons.CHECK_CIRCLE_ROUNDED if right else ft.Icons.CANCEL_ROUNDED
        go = (lambda _: then()) if then != self.next else (lambda _: self.next())
        controls: list[ft.Control] = [
            ft.Row([ft.Icon(icon, color=WHITE, size=30), title(head, 24, WHITE)], spacing=10),
        ]
        if detail:
            controls.append(ft.Text(detail, color=WHITE, size=16, font_family="JetBrainsMono"
                                    if "\n" in detail else None, max_lines=8))
        controls.append(button(label, go, WHITE, color, shade))
        if then == self.retry:
            controls.append(ft.TextButton(
                content=ft.Text("Show the solution", color=WHITE, font_family=BOLD),
                on_click=lambda _: self.reveal(), width=math.inf, height=44))
        self.bottom.content = ft.Container(
            ft.Column(controls, spacing=12, tight=True), bgcolor=color, padding=24,
            border_radius=ft.BorderRadius.only(top_left=28, top_right=28),
        )
        self.app.keys = {"Enter": lambda: then(), "ctrl+Enter": lambda: then()}
        self.page.update()

    def retry(self, _=None) -> None:
        self.body.disabled = False
        enable(self.check, True)
        self.bottom.content = ft.Container(self.check, padding=24)
        self.app.keys = {"ctrl+Enter": lambda: self.page.run_task(self.verify)}
        self.page.update()

    def reveal(self) -> None:
        self.answer = self.editor.value = self.queue[0]["solution"]
        self.output.controls = []
        self.retry()

    # ---------------------------------------------------------- challenge

    async def clock(self) -> None:
        end = time.monotonic() + CHALLENGE_SECONDS
        while not self.over:
            left = math.ceil(end - time.monotonic())
            if left <= 0:
                return self.end()
            if left <= 5 and left != getattr(self, "last_tick", None):
                self.last_tick = left
                self.play("tick")
            if hasattr(self, "timer") and self.timer.page:
                self.timer.value = f"{left // 60}:{left % 60:02}"
                self.timer.color = ERROR if left <= 10 else FOREGROUND
                self.timer.update()
            await asyncio.sleep(0.25)

    # ---------------------------------------------------------------- end

    def end(self) -> None:
        if self.over:
            return
        self.over = True
        today = date.today()
        p = self.progress
        perfect = self.mode == "lesson" and self.first_try == self.total
        if self.mode == "challenge":
            new_best = self.score > p.best_challenge
            p.best_challenge = max(p.best_challenge, self.score)
        p.finish(self.lesson.id if self.mode == "lesson" else None, today, perfect)
        save(p, self.app.save_path)
        new = [b for b in badges(p) if b.earned and b.title not in self.badges_before]

        if self.mode == "challenge":
            head = "Time's up!"
            line = f"{self.score} correct answer{'s' * (self.score != 1)}"
            line += ". New record!" if new_best and self.score else \
                f". Your record: {p.best_challenge}."
            stats = [("Score", str(self.score)), ("Points", f"+{self.earned}"),
                     ("Record", str(p.best_challenge))]
        else:
            head = {"lesson": "Lesson complete", "review": "Review complete",
                    "practice": "Practice complete"}[self.mode]
            line = "Not a single mistake!" if self.first_try == self.total else \
                "Your mistakes will come back in reviews."
            minutes = max(1, round((time.monotonic() - self.started) / 60))
            stats = [("Points", f"+{self.earned}"),
                     ("First try", f"{round(100 * self.first_try / self.total)}%"),
                     ("Time", f"{minutes} min")]

        goal = min(1, p.today_points(today) / p.goal)
        tiles = ft.Row([
            ft.Container(ft.Column([
                ft.Text(v, size=24, font_family=BOLD, color=FOREGROUND),
                ft.Text(k, size=13, color=MUTED, text_align=ft.TextAlign.CENTER),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2),
                bgcolor=SURFACE, border_radius=16, padding=12, expand=True)
            for k, v in stats], spacing=10)
        extra: list[ft.Control] = [
            ft.Row([ft.Text("Daily goal", color=FOREGROUND, font_family=BOLD),
                    ft.Text(f"{p.today_points(today)} / {p.goal} points", color=MUTED)],
                   alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.ProgressBar(value=goal, bar_height=12, border_radius=6, color=MANGO,
                           bgcolor=LINE),
        ]
        for b in new:
            extra.append(ft.Container(ft.Row([
                ft.Icon(ft.Icons.WORKSPACE_PREMIUM_ROUNDED, color=MANGO, size=30),
                ft.Column([ft.Text(f"New badge: {b.title}", color=FOREGROUND,
                                   font_family=BOLD), ft.Text(b.detail, color=MUTED, size=14)],
                          spacing=0, expand=True)]), bgcolor=SURFACE, border_radius=16, padding=14))

        self.play("badge" if new else "complete")
        self.app.keys = {"Enter": lambda: self.app.home()}
        self.app.show(
            BACKGROUND,
            ft.Container(
                ft.Container(ft.Image("colu.svg", width=210, height=210,
                                      semantics_label="Colu, the mascot"),
                             bgcolor=CREAM, shape=ft.BoxShape.CIRCLE, width=260, height=260,
                             alignment=ft.Alignment.CENTER),
                expand=True, alignment=ft.Alignment.CENTER,
            ),
            ft.Container(ft.Column([
                title(head, 32, text_align=ft.TextAlign.CENTER),
                ft.Text(line, size=16, color=MUTED, text_align=ft.TextAlign.CENTER),
                tiles, *extra,
                button("Continue", lambda _: self.app.home()),
            ], spacing=14, horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                scroll=ft.ScrollMode.AUTO), padding=24),
        )
