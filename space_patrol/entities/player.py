from entities.base_entity import BaseEntity
from core.field import GameField
from entities.projectile import Projectile

class Player(BaseEntity):
    def __init__(self, pos_x, pos_y, symbol, lives, alive=True):
        super().__init__(pos_x, pos_y,symbol, alive)
        self.lives = lives
        self.shoot_cooldown = 0.4
        self.last_shot_time = 0
        self.laser_beam_charges = 0

    def decrease_lives(self):
        self.lives -= 1

    def move_left(self,field: GameField):
        new_x = self.pos_x - 1
        if field.is_inside(new_x, self.pos_y):
            self.pos_x -= 1

    def move_right(self,field: GameField):
        new_x = self.pos_x + 1
        if field.is_inside(new_x, self.pos_y):
            self.pos_x += 1

    def shoot(self, current_time):
        if current_time - self.last_shot_time < self.shoot_cooldown:
            return None

        self.last_shot_time = current_time
        return Projectile(self.pos_x, self.pos_y - 1, "│", True)