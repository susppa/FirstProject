from entities.base_entity import BaseEntity
from core.field import GameField


class Projectile(BaseEntity):
    def __init__(self, pos_x, pos_y, symbol, alive, dx=0, dy=-1):
        super().__init__(pos_x, pos_y, symbol, alive)
        self.dx = dx
        self.dy = dy

    def move(self, field: GameField):
        new_x = self.pos_x + self.dx
        new_y = self.pos_y + self.dy

        if field.is_inside(new_x, new_y):
            self.pos_x = new_x
            self.pos_y = new_y
        else:
            self.mark_destroyed()