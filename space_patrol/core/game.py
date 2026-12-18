from core.field import GameField
from core.enemy_formation import EnemyFormation
from entities.player import Player
from entities.enemy import Enemy, Boss
import time
import random
from entities.projectile import Projectile
from entities.power_up import PowerUp
from config import DEFAULT_CONTROLS

class Game:
    def __init__(self, current_level=1, controls=None):
        self.current_level = current_level
        self.controls = controls or DEFAULT_CONTROLS.copy()
        self.field = GameField()
        self.player = Player(self.field.width // 2, self.field.height - 2, "▲", 3)
        self.enemy_formation = EnemyFormation(rows=2, columns=5, start_x=4, start_y=1, gap_x=5)
        self.enemy_formation.create_enemies()
        self.projectiles = []
        self.score = 0
        self.start_time = time.monotonic()
        self.enemy_projectiles = []
        self.enemy_shot_interval = 2.5
        self.last_enemy_shot_time = time.monotonic()
        self.enemy_projectile_move_interval = 0.2
        self.last_enemy_projectile_move_time = time.monotonic()
        self.enemy_move_interval = 1.5
        self.enemy_shot_count = 0
        self.power_ups = []
        self.last_power_up_move_time = time.monotonic()
        self.power_up_spawn_interval = 8.0
        self.last_power_up_spawn_time = time.monotonic()
        self.laser_beam_active_until = 0
        self.boss = None
        self.boss_minions = []
        self.boss_phase_started = False
        self.won = False
        self.victory_time = 0
        self.lost = False
        self.defeat_time = 0

    def handle_key(self, key, current_time):
        if self.won or self.lost:
            return

        if key == self.controls["left"]:
            self.player.move_left(self.field)
        elif key == self.controls["right"]:
            self.player.move_right(self.field)
        elif key == self.controls["shoot"]:
            if self.player.laser_beam_charges > 0:
                self.shoot_laser_beam(current_time)
            else:
                projectile = self.player.shoot(current_time)
                if projectile is not None:
                    self.projectiles.append(projectile)

    def enemy_shoot(self, current_time):
        if current_time - self.last_enemy_shot_time < self.enemy_shot_interval:
            return

        if self.current_level == 3 and self.boss_phase_started:
            alive_enemies = [
                enemy for enemy in self.enemy_formation.enemies if enemy.alive
            ] + self.boss_minions
        else:
            alive_enemies = [enemy for enemy in self.enemy_formation.enemies if enemy.alive]

        if not alive_enemies:
            return

        shooter = random.choice(alive_enemies)
        self.enemy_shot_count += 1

        if self.current_level in (2, 3) and self.enemy_shot_count % 4 == 0:
            for dx in (-1, 0, 1):
                projectile = Projectile(shooter.pos_x, shooter.pos_y + 1, "*", True, dx=dx, dy=1)
                self.enemy_projectiles.append(projectile)
        else:
            projectile = Projectile(shooter.pos_x, shooter.pos_y + 1, "!", True, dx=0, dy=1)
            self.enemy_projectiles.append(projectile)

        self.last_enemy_shot_time = current_time

    def update_enemy_projectiles(self, current_time):
        if current_time - self.last_enemy_projectile_move_time < self.enemy_projectile_move_interval:
            return

        self.last_enemy_projectile_move_time = current_time

        for projectile in self.enemy_projectiles:
            projectile.move(self.field)

            if (
                projectile.alive
                and projectile.pos_x == self.player.pos_x
                and projectile.pos_y == self.player.pos_y
            ):
                projectile.mark_destroyed()
                self.player.decrease_lives()
                if self.player.lives <= 0:
                    self.lost = True
                    self.defeat_time = current_time
                    break

        self.enemy_projectiles = [
            projectile for projectile in self.enemy_projectiles if projectile.alive
        ]

    def update_power_ups(self, current_time):
        if (
            self.current_level >= 2
            and current_time - self.last_power_up_spawn_time >= self.power_up_spawn_interval
        ):
            if self.player.laser_beam_charges == 0 and not self.power_ups:
                x = self.player.pos_x + random.randint(-5, 5)
                x = max(0, min(self.field.width - 1, x))
                self.power_ups.append(PowerUp(x, 0))
            self.last_power_up_spawn_time = current_time

        if current_time - self.last_power_up_move_time < 0.2:
            return

        self.last_power_up_move_time = current_time

        for power_up in self.power_ups:
            power_up.move_down(self.field)

            if power_up.alive and power_up.pos_x == self.player.pos_x and power_up.pos_y == self.player.pos_y:
                self.player.laser_beam_charges = 1
                power_up.mark_destroyed()

        self.power_ups = [power_up for power_up in self.power_ups if power_up.alive]

    def shoot_laser_beam(self, current_time):
        if self.player.laser_beam_charges == 0:
            return

        self.player.laser_beam_charges = 0
        self.laser_beam_active_until = current_time + 0.25

        for enemy in self.enemy_formation.enemies:
            if enemy.alive and enemy.pos_x == self.player.pos_x:
                enemy.mark_destroyed()
                self.score += enemy.points

        if self.boss is not None and self.boss.alive:
            if self.boss.pos_x <= self.player.pos_x < self.boss.pos_x + self.boss.size:
                self.boss.take_hit()
                self.finish_boss_if_destroyed(current_time)

    def check_level_transition(self):
        if any(enemy.alive for enemy in self.enemy_formation.enemies):
            return

        if self.current_level == 1:
            self.current_level = 2
            self.enemy_formation = EnemyFormation(
                rows=3,
                columns=4,
                start_x=7,
                start_y=1,
                gap_x=5
            )
            self.enemy_formation.create_enemies()
            self.enemy_move_interval = 0.8
            self.enemy_shot_interval = 1.0
            self.enemy_shot_count = 0
            self.last_enemy_shot_time = time.monotonic()
            self.last_power_up_spawn_time = time.monotonic()
            x = self.player.pos_x + random.randint(-5, 5)
            x = max(0, min(self.field.width - 1, x))
            self.power_ups.append(PowerUp(x, 0))
            self.enemy_projectiles.clear()
        elif self.current_level == 2:
            self.current_level = 3
            self.enemy_formation = EnemyFormation(
                rows=3,
                columns=4,
                start_x=7,
                start_y=1,
                gap_x=5
            )
            self.enemy_formation.create_enemies()
            self.enemy_move_interval = 0.8
            self.boss_phase_started = True
            self.boss = Boss((self.field.width - 3) // 2, 1)
            self.boss_minions = [
                Enemy(2, 3, "M", 0, hp=999),
                Enemy(self.field.width - 3, 3, "M", 0, hp=999),
            ]
            self.enemy_shot_interval = 0.8
            self.enemy_shot_count = 0
            self.last_enemy_shot_time = time.monotonic()
            self.enemy_projectiles.clear()

    def finish_boss_if_destroyed(self, current_time):
        if self.boss is not None and not self.boss.alive and not self.won:
            self.score += self.boss.points
            self.won = True
            self.victory_time = current_time

    def update_projectiles(self):
        for projectile in self.projectiles:
            projectile.move(self.field)

            if (
                projectile.alive
                and self.boss is not None
                and self.boss.alive
                and self.boss.contains(projectile.pos_x, projectile.pos_y)
            ):
                projectile.mark_destroyed()
                self.boss.take_hit()
                self.finish_boss_if_destroyed(time.monotonic())
                continue

            for enemy in self.enemy_formation.enemies:
                if (
                    projectile.alive
                    and enemy.alive
                    and projectile.pos_x == enemy.pos_x
                    and projectile.pos_y == enemy.pos_y
                ):
                    projectile.mark_destroyed()
                    enemy.take_hit()

                    if not enemy.alive:
                        self.score += enemy.points

        self.projectiles = [projectile for projectile in self.projectiles if projectile.alive]
