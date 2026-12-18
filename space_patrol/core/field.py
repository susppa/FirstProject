class GameField:
    def __init__(self, width=30, height=12):
        self.width = width
        self.height = height

    def is_inside(self, x, y) -> bool:
        return 0 <= x < self.width and 0 <= y < self.height

