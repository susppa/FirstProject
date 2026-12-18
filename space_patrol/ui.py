import time
import curses


class GameUI:
    def key_name(self, key):
        names = {
            ord(" "): "Space",
            curses.KEY_LEFT: "←",
            curses.KEY_RIGHT: "→",
            curses.KEY_UP: "↑",
            curses.KEY_DOWN: "↓",
        }
        if key in names:
            return names[key]
        if 0 <= key < 128:
            return chr(key).upper()
        return str(key)

    def show_menu(self, screen, controls):
        options = ["Начать игру", "Настроить кнопки", "Выход"]
        selected = 0
        screen.timeout(-1)
        screen.keypad(True)

        while True:
            screen.erase()
            screen.border()
            screen.addstr(2, 2, "SPACE PATROL")
            screen.addstr(4, 2, "Выбери действие:")

            for index, option in enumerate(options):
                marker = ">" if index == selected else " "
                screen.addstr(6 + index, 2, f"{marker} {option}")

            screen.addstr(11, 2, "↑/↓ — выбор | Enter — подтвердить")
            screen.refresh()
            key = screen.getch()

            if key in (curses.KEY_UP, ord("w")):
                selected = (selected - 1) % len(options)
            elif key in (curses.KEY_DOWN, ord("s")):
                selected = (selected + 1) % len(options)
            elif key in (10, 13, curses.KEY_ENTER):
                if selected == 0:
                    return True
                if selected == 1:
                    self.edit_controls(screen, controls)
                else:
                    return False

    def edit_controls(self, screen, controls):
        actions = [
            ("left", "Движение влево"),
            ("right", "Движение вправо"),
            ("shoot", "Выстрел / лазер"),
        ]
        selected = 0

        while True:
            screen.erase()
            screen.border()
            screen.addstr(2, 2, "НАСТРОЙКА КНОПОК")

            for index, (action, label) in enumerate(actions):
                marker = ">" if index == selected else " "
                screen.addstr(
                    4 + index,
                    2,
                    f"{marker} {label}: {self.key_name(controls[action])}"
                )

            screen.addstr(9, 2, "Enter — изменить | Esc — назад")
            screen.refresh()
            key = screen.getch()

            if key == 27:
                return
            if key == curses.KEY_UP:
                selected = (selected - 1) % len(actions)
            elif key == curses.KEY_DOWN:
                selected = (selected + 1) % len(actions)
            elif key in (10, 13, curses.KEY_ENTER):
                self.change_control(screen, controls, actions[selected][0], actions[selected][1])

    def change_control(self, screen, controls, action, label):
        screen.erase()
        screen.border()
        screen.addstr(3, 2, f"Новая кнопка для действия: {label}")
        screen.addstr(5, 2, "Нажми клавишу (Esc — отмена)")
        screen.refresh()
        new_key = screen.getch()

        if new_key == 27:
            return

        occupied = list(controls.values()) + [ord("q"), ord("Q")]
        if new_key in occupied or new_key in (10, 13, curses.KEY_ENTER):
            screen.addstr(7, 2, "Эта клавиша уже занята")
            screen.refresh()
            screen.getch()
            return

        controls[action] = new_key

    def draw(self, screen, game):
        screen.erase()
        screen_height, screen_width = screen.getmaxyx()

        if screen_height < 22 or screen_width < 44:
            screen.addstr(0, 0, "Увеличь окно терминала")
            screen.refresh()
            return

        screen.border()

        elapsed = int(time.monotonic() - game.start_time)
        minutes, seconds = divmod(elapsed, 60)

        screen.addstr(
            1,
            2,
            f"SPACE PATROL | L{game.current_level} | {minutes:02}:{seconds:02} | Q: выход"
        )
        left_key = self.key_name(game.controls["left"])
        right_key = self.key_name(game.controls["right"])
        shoot_key = self.key_name(game.controls["shoot"])
        screen.addstr(2, 2, f"{left_key}/{right_key}: двиг | {shoot_key}: выстрел / лазер")

        field_left = (screen_width - (game.field.width + 2)) // 2
        field_top = 3
        field_right = field_left + game.field.width + 1
        field_bottom = field_top + game.field.height + 1

        screen.addstr(field_top, field_left, "╔" + "═" * game.field.width + "╗")
        screen.addstr(field_bottom, field_left, "╚" + "═" * game.field.width + "╝")

        for y in range(field_top + 1, field_bottom):
            screen.addch(y, field_left, "║")
            screen.addch(y, field_right, "║")

        for enemy in game.enemy_formation.enemies:
            if enemy.alive:
                if enemy.hp == 4:
                    color = curses.color_pair(1)
                elif enemy.hp == 3:
                    color = curses.color_pair(2)
                elif enemy.hp == 2:
                    color = curses.color_pair(3)
                else:
                    color = curses.color_pair(4)

                screen.addch(
                    enemy.pos_y + field_top + 1,
                    enemy.pos_x + field_left + 1,
                    enemy.symbol,
                    color
                )

        for minion in game.boss_minions:
            screen.addch(
                minion.pos_y + field_top + 1,
                minion.pos_x + field_left + 1,
                minion.symbol,
                curses.color_pair(2)
            )

        if game.boss is not None and game.boss.alive:
            if game.boss.hp > game.boss.max_hp * 0.75:
                boss_color = curses.color_pair(1)
            elif game.boss.hp > game.boss.max_hp * 0.5:
                boss_color = curses.color_pair(2)
            elif game.boss.hp > game.boss.max_hp * 0.25:
                boss_color = curses.color_pair(3)
            else:
                boss_color = curses.color_pair(4)

            for y in range(game.boss.size):
                for x in range(game.boss.size):
                    screen.addch(
                        game.boss.pos_y + y + field_top + 1,
                        game.boss.pos_x + x + field_left + 1,
                        game.boss.symbol,
                        boss_color
                    )

            screen.addstr(
                field_top + 1,
                field_left + 2,
                f"БОСС {game.boss.hp}/{game.boss.max_hp}",
                boss_color
            )

        for power_up in game.power_ups:
            if power_up.alive:
                screen.addch(
                    power_up.pos_y + field_top + 1,
                    power_up.pos_x + field_left + 1,
                    power_up.symbol
                )

        for projectile in game.projectiles:
            screen.addch(
                projectile.pos_y + field_top + 1,
                projectile.pos_x + field_left + 1,
                projectile.symbol
            )

        for projectile in game.enemy_projectiles:
            screen.addch(
                projectile.pos_y + field_top + 1,
                projectile.pos_x + field_left + 1,
                projectile.symbol
            )

        if time.monotonic() < game.laser_beam_active_until:
            for y in range(game.player.pos_y):
                screen.addch(
                    y + field_top + 1,
                    game.player.pos_x + field_left + 1,
                    "║"
                )

        screen.addch(
            game.player.pos_y + field_top + 1,
            game.player.pos_x + field_left + 1,
            game.player.symbol
        )

        if game.won and game.boss is not None:
            for y in range(game.boss.size):
                for x in range(game.boss.size):
                    screen.addch(
                        game.boss.pos_y + y + field_top + 1,
                        game.boss.pos_x + x + field_left + 1,
                        "*",
                        curses.color_pair(3)
                    )
            victory_text = "ПОБЕДА!!"
            screen.addstr(
                screen_height // 2,
                (screen_width - len(victory_text)) // 2,
                victory_text,
                curses.color_pair(1)
            )
        elif game.lost:
            defeat_text = "ПОРАЖЕНИЕ"
            screen.addstr(
                screen_height // 2,
                (screen_width - len(defeat_text)) // 2,
                defeat_text,
                curses.color_pair(4)
            )

        stats_y = screen_height - 2
        third_width = (screen_width - 2) // 3
        centers = [
            third_width // 2 + 1,
            third_width + third_width // 2 + 1,
            2 * third_width + third_width // 2 + 1,
        ]
        laser_status = "Laser: CHARGED" if game.player.laser_beam_charges else "Laser: —"
        stats = [
            f"Счёт: {game.score}",
            f"Жизни: {game.player.lives}",
            laser_status,
        ]

        for center, text in zip(centers, stats):
            screen.addstr(stats_y, center - len(text) // 2, text)

        screen.refresh()
