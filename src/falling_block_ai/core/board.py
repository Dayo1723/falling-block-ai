from falling_block_ai.core.tetromino import Tetromino


class Board:
    WIDTH = 10
    HEIGHT = 24

    def __init__(self) -> None:
        self._grid = [[0] * self.WIDTH for _ in range(self.HEIGHT)]

    def is_in_bounds(self, x: int, y: int) -> bool:
        return (0 <= x < self.WIDTH) and (0 <= y < self.HEIGHT)

    def can_place(self, piece: Tetromino) -> bool:
        for x, y in piece.cells():
            if not self.is_in_bounds(x, y) or self._grid[y][x] != 0:
                return False

        return True
