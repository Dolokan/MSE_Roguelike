# src/application/game_session.py
from src.combat.domain.model.Player import Player


class GameSession:
    def __init__(self, player: Player) -> None:
        self.player = player
        self.is_paused = False

    def toggle_pause(self) -> None:
        # Toggle paused state for shop overlay or debug shortcut
        self.is_paused = not self.is_paused

    def open_shop(self) -> None:
        # Pause simulation when level-up triggers the upgrade shop
        self.is_paused = True

    def close_shop(self) -> None:
        # Resume simulation after upgrade selection
        self.is_paused = False

    def step(self, dt: float, move_dx: float, move_dy: float) -> None:
        # Halt world simulation while shop menu is open
        if self.is_paused:
            return

        # Update player position based on normalized input direction
        self.player.move(move_dx, move_dy, dt)