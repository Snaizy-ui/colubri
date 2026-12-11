"""Colours, fonts and the small widgets shared by every screen."""

import builtins
import io
import keyword
import math
import tokenize

import flet as ft

TEAL, TEAL_DARK, TEAL_LIGHT = "#0E7C86", "#0A6169", "#5FB3B8"
MANGO, MANGO_DARK, CREAM = "#FFB020", "#D98A06", "#FFE3A3"
INK, FOAM, WHITE = "#12343B", "#F2FBF9", "#FFFFFF"
CHILI, CHILI_DARK, LEAF, LEAF_DARK = "#C93F20", "#9E2F15", "#1F7A48", "#155C35"
# Dark theme: each colour is named after its role.
BACKGROUND, DEEP, SURFACE, SELECTED = "#0F1F23", "#0B363C", "#17303A", "#1D4A52"
FOREGROUND, CODE_BG, OUTPUT_BG, ERROR = "#EAF6F4", "#081417", "#12282E", "#FF8A6E"
MUTED, LINE = "#9DB9BC", "#2C4A52"
BOLD, MONO = "LexendBold", "JetBrainsMono"
WIDTH = 480


def title(text: str, size: int = 26, color: str = FOREGROUND, **kw) -> ft.Text:
    return ft.Text(text, size=size, color=color, font_family=BOLD,
                   style=ft.TextStyle(height=1.25), **kw)


def text(value: str, size: int = 16, color: str = MUTED, **kw) -> ft.Text:
    return ft.Text(value, size=size, color=color, style=ft.TextStyle(height=1.45), **kw)


def button(label: str, on_click, bg: str = MANGO, color: str = INK,
           shade: str = MANGO_DARK, enabled: bool = True) -> ft.Container:
    """A big raised button; `enable()` switches it on or off."""
    b = ft.Container(
        ft.Text(label, size=17, font_family=BOLD),
        height=56, border_radius=16, alignment=ft.Alignment.CENTER, ink=True,
        data=(on_click, bg, color, shade),
    )
    enable(b, enabled)
    return b


def enable(b: ft.Container, on: bool) -> None:
    on_click, bg, color, shade = b.data
    b.on_click = on_click if on else None
    b.bgcolor = bg if on else LINE
    b.content.color = color if on else MUTED
    b.border = ft.Border.only(bottom=ft.BorderSide(4, shade if on else "#22393F"))


def card(content: ft.Control, on_click=None, selected: bool = False, padding=18) -> ft.Container:
    return ft.Container(
        content, padding=padding, border_radius=16, ink=on_click is not None,
        on_click=on_click, bgcolor=SELECTED if selected else SURFACE,
        border=ft.Border(
            left=ft.BorderSide(2, TEAL_LIGHT if selected else LINE),
            top=ft.BorderSide(2, TEAL_LIGHT if selected else LINE),
            right=ft.BorderSide(2, TEAL_LIGHT if selected else LINE),
            bottom=ft.BorderSide(4, TEAL_LIGHT if selected else LINE),
        ),
    )


def choice(value: str, on_click, selected: bool = False, key: str = "") -> ft.Container:
    """An answer or a line of code to tap; `key` is its keyboard shortcut."""
    row: list[ft.Control] = []
    if key:
        row.append(ft.Container(ft.Text(key, size=13, color=MUTED, font_family=BOLD),
                                width=26, height=26, border_radius=8, alignment=ft.Alignment.CENTER,
                                border=ft.Border.all(1.5, LINE)))
    row.append(ft.Text(value, size=16, font_family=MONO, color=FOREGROUND, expand=True))
    pad = ft.Padding.symmetric(horizontal=16, vertical=15)
    return card(ft.Row(row, spacing=14), on_click, selected, padding=pad)


# ------------------------------------------------------ syntax colours

BUILTINS = set(dir(builtins))
STRING = {"STRING", "FSTRING_START", "FSTRING_MIDDLE", "FSTRING_END"}


def spans(code: str) -> list[ft.TextSpan]:
    """Split Python code into coloured pieces, without losing a single character."""
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(code).readline))
    except (tokenize.TokenError, SyntaxError):
        return [ft.TextSpan(code)]
    starts = [0]
    for line in code.splitlines(keepends=True):
        starts.append(starts[-1] + len(line))
    out: list[ft.TextSpan] = []
    pos = 0
    for t in tokens:
        a = starts[t.start[0] - 1] + t.start[1] if t.start[0] <= len(starts) else len(code)
        b = starts[t.end[0] - 1] + t.end[1] if t.end[0] <= len(starts) else len(code)
        if a < pos or a == b:
            continue
        if a > pos:
            out.append(ft.TextSpan(code[pos:a]))
        name = tokenize.tok_name[t.type]
        color = None
        if name in STRING:
            color = "#9EE6B8"
        elif name == "NUMBER":
            color = "#FFA37F"
        elif name == "COMMENT":
            color = "#7FA3A8"
        elif name == "NAME" and keyword.iskeyword(t.string):
            color = MANGO
        elif name == "NAME" and t.string in BUILTINS:
            color = "#86CFF2"
        out.append(ft.TextSpan(code[a:b], ft.TextStyle(color=color) if color else None))
        pos = b
    if pos < len(code):
        out.append(ft.TextSpan(code[pos:]))
    return out


def code_panel(code: str, size: int = 16) -> ft.Container:
    return ft.Container(
        ft.Text(spans=spans(code), size=size, font_family=MONO, color=FOAM, selectable=True,
                style=ft.TextStyle(height=1.6)),
        bgcolor=CODE_BG, border_radius=16, padding=20, width=math.inf,
    )


def editor(value: str, on_change, hint: str = "Write your program here") -> ft.TextField:
    # "Smart" quotes and dashes would break the code.
    return ft.TextField(
        value=value, multiline=True, min_lines=7, width=math.inf, on_change=on_change,
        hint_text=hint, hint_style=ft.TextStyle(color="#7FA3A8", font_family=MONO),
        text_style=ft.TextStyle(font_family=MONO, size=16, height=1.6, color=FOAM),
        cursor_color=MANGO, bgcolor=CODE_BG, filled=True, border_radius=16, border_width=0,
        content_padding=20, autocorrect=False, enable_suggestions=False,
        smart_quotes_type=False, smart_dashes_type=False,
    )


def code_keys(field: ft.TextField, on_insert) -> ft.Row:
    """Characters that are hard to type, inserted at the cursor."""
    cursor = [len(field.value or "")] * 2

    def moved(e) -> None:
        cursor[:] = sorted((e.selection.base_offset, e.selection.extent_offset))

    field.on_selection_change = moved

    async def insert(e) -> None:
        value = field.value or ""
        a, b = (min(max(c, 0), len(value)) for c in cursor)
        field.value = value[:a] + e.control.data + value[b:]
        cursor[:] = [a + len(e.control.data)] * 2
        field.selection = ft.TextSelection(*cursor)
        on_insert(field.value)
        field.update()
        await field.focus()

    keys = [("indent", "    ", "4 spaces"), ("(", "(", "a bracket"), (")", ")", "a bracket"),
            ('"', '"', "a quote"), (":", ":", "a colon"), ("=", "=", "an equals sign"),
            ("[", "[", "a square bracket"), ("]", "]", "a square bracket"),
            ("{", "{", "a curly bracket"), ("}", "}", "a curly bracket")]
    return ft.Row([
        ft.OutlinedButton(
            content=ft.Text(label, font_family=MONO, size=16, color=FOREGROUND), data=value,
            on_click=insert, tooltip=f"Insert {tip}", height=44,
            style=ft.ButtonStyle(padding=12, shape=ft.RoundedRectangleBorder(radius=10),
                                 side=ft.BorderSide(1.5, LINE)),
        )
        for label, value, tip in keys
    ], spacing=6, scroll=ft.ScrollMode.HIDDEN)


def output_panel(out: str, error: str = "") -> ft.Container:
    lines: list[ft.Control] = []
    if out or not error:
        lines.append(ft.Text(out or "(nothing is shown)", font_family=MONO, size=15,
                             color=FOREGROUND if out else MUTED, selectable=True))
    if error:
        lines.append(ft.Text(error, size=15, color=ERROR, selectable=True))
    return ft.Container(ft.Column(lines, spacing=8), bgcolor=OUTPUT_BG, border_radius=16,
                        padding=18, width=math.inf)


def chip(icon, value: str, color: str, tip: str) -> ft.Container:
    return ft.Container(
        ft.Row([ft.Icon(icon, color=color, size=22),
                ft.Text(value, color=WHITE, font_family=BOLD, size=16)], spacing=6, tight=True),
        tooltip=tip, padding=ft.Padding.symmetric(horizontal=12, vertical=6), border_radius=20,
        bgcolor=TEAL_DARK,
    )
