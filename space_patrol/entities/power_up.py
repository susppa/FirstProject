from entities.base_entity import BaseEntity
from core.field import GameField


class PowerUp(BaseEntity):
    def __init__(self, pos_x, pos_y):
        super().__init__(pos_x, pos_y, "L", True)

    def move_down(self, field: GameField):
        new_y = self.pos_y + 1
        if field.is_inside(self.pos_x, new_y):
            self.pos_y = new_y
        else:
            self.mark_destroyed()