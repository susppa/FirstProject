from entities.base_entity import BaseEntity


class Enemy(BaseEntity):
    def __init__(self, pos_x, pos_y, symbol, points, alive=True, hp=4):
        super().__init__(pos_x, pos_y, symbol, alive)
        self.points = points
        self.hp = hp
        self.max_hp = hp

    def take_hit(self):
        self.hp -= 1
        if self.hp <= 0:
            self.mark_destroyed()

class LineEnemy(Enemy):
    def __init__(self,pos_x,pos_y,symbol,points,alive=True):
        super().__init__(pos_x,pos_y,symbol,points,alive)

    def move(self):
        self.pos_y += 1


class Boss(Enemy):
    def __init__(self, pos_x, pos_y):
        super().__init__(pos_x, pos_y, "█", 500, hp=40)
        self.size = 3
        self.direction = 1

    def contains(self, x, y):
        return (
            self.pos_x <= x < self.pos_x + self.size
            and self.pos_y <= y < self.pos_y + self.size
        )

    def move(self, field):
        if self.pos_x + self.direction < 0 or self.pos_x + self.size + self.direction > field.width:
            self.direction *= -1

        self.pos_x += self.direction

