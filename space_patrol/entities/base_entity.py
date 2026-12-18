from abc import ABC, abstractmethod

class BaseEntity(ABC):

    def __init__(self,pos_x,pos_y,symbol,alive=True):
        self.pos_x = pos_x
        self.pos_y = pos_y
        self.symbol = symbol
        self.alive = alive

    def mark_destroyed(self):
        self.alive = False

    def shift(self, dx: int, dy: int) -> None:
        self.pos_x += dx
        self.pos_y += dy