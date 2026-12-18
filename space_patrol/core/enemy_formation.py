from entities.enemy import Enemy


class EnemyFormation:
    def __init__(self, rows, columns, start_x, start_y, gap_x=3, gap_y=2):
        self.rows = rows
        self.columns = columns
        self.start_x = start_x
        self.start_y = start_y
        self.gap_x = gap_x
        self.gap_y = gap_y
        self.enemies = []
        self.direction = 1

    def create_enemies(self):
        for row in range(self.rows):
            for column in range(self.columns):
                x = self.start_x + column * self.gap_x
                y = self.start_y + row * self.gap_y

                enemy = Enemy(x, y, "V", 10)
                self.enemies.append(enemy)

    def move(self, field):
        reached_edge = False

        for enemy in self.enemies:
            if enemy.alive and not field.is_inside(
                    enemy.pos_x + self.direction,
                    enemy.pos_y
            ):
                reached_edge = True
                break

        if reached_edge:
            self.direction *= -1
            for enemy in self.enemies:
                if enemy.alive:
                    enemy.shift(0, 1)
        else:
            for enemy in self.enemies:
                if enemy.alive:
                    enemy.shift(self.direction, 0)