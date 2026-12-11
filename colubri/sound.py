"""Sound effects. Without the audio module the app stays silent instead of crashing."""

import flet as ft

try:
    from flet_audio import Audio
except ImportError:  # audio module missing
    Audio = None

NAMES = ("tap", "correct", "wrong", "combo", "complete", "badge", "tick")


class Sounds:
    def __init__(self, page: ft.Page, enabled) -> None:
        self.page, self.enabled = page, enabled
        # Keep the players here: Flet removes the ones nothing refers to any more.
        self.players = {n: Audio(src=f"sfx/{n}.wav", volume=0.8) for n in NAMES} if Audio else {}

    def play(self, name: str) -> None:
        player = self.players.get(name)
        if player and self.enabled():
            self.page.run_task(player.play)
