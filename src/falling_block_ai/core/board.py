from falling_block_ai.core.tetromino import Tetromino, TetrominoType

type BoardCell = TetrominoType | None
type BoardSnapshot = tuple[tuple[BoardCell, ...], ...]


class Board:
    WIDTH = 10
    HEIGHT = 24
    HIDDEN_ROWS = 4

    def __init__(self) -> None:
        self._grid: list[list[BoardCell]] = [
            [None] * self.WIDTH for _ in range(self.HEIGHT)
        ]

    def is_in_bounds(self, x: int, y: int) -> bool:
        return (0 <= x < self.WIDTH) and (0 <= y < self.HEIGHT)

    def can_place(self, piece: Tetromino) -> bool:
        for x, y in piece.cells():
            if not self.is_in_bounds(x, y) or self._grid[y][x] is not None:
                return False

        return True

    def snapshot(self) -> BoardSnapshot:
        return tuple(tuple(row) for row in self._grid)
