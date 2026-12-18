import curses
import time
from core.game import Game
from ui import GameUI
from config import DEFAULT_CONTROLS


def run_game(screen):
    curses.curs_set(0)
    screen.keypad(True)

    curses.start_color()
    curses.use_default_colors()

    orange = 208 if curses.COLORS >= 256 else curses.COLOR_RED

    curses.init_pair(1, curses.COLOR_GREEN, -1)
    curses.init_pair(2, curses.COLOR_YELLOW, -1)
    curses.init_pair(3, orange, -1)
    curses.init_pair(4, curses.COLOR_RED, -1)

    ui = GameUI()
    controls = DEFAULT_CONTROLS.copy()
    if not ui.show_menu(screen, controls):
        return

    screen.timeout(50)
    game = Game(controls=controls)
    last_enemy_move = time.monotonic()

    while True:
        key = screen.getch()

        if key == ord("q"):
            break

        current_time = time.monotonic()

        if game.won or game.lost:
            ui.draw(screen, game)
            end_time = game.victory_time if game.won else game.defeat_time
            if current_time - end_time >= 3:
                break
            continue

        if current_time - last_enemy_move >= game.enemy_move_interval:
            if (
                game.current_level == 3
                and game.boss_phase_started
                and game.boss is not None
                and game.boss.alive
            ):
                game.boss.move(game.field)

            if any(enemy.alive for enemy in game.enemy_formation.enemies):
                game.enemy_formation.move(game.field)
            last_enemy_move = current_time

        game.handle_key(key, current_time)
        game.enemy_shoot(current_time)
        game.update_enemy_projectiles(current_time)
        game.update_power_ups(current_time)
        game.update_projectiles()
        game.check_level_transition()
        ui.draw(screen, game)


if __name__ == "__main__":
    curses.wrapper(run_game)
