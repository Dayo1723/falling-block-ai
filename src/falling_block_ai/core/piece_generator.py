import random

from falling_block_ai.core.tetromino import TetrominoType


class PieceGenerator:
    PREVIEW_COUNT = 3

    def __init__(self, seed: int | None = None) -> None:
        self._rng = random.Random(seed)
        self._queue: list[TetrominoType] = []
        self._refill()

    def _refill(self) -> None:
        while len(self._queue) < max(1, self.PREVIEW_COUNT):
            bag = list(TetrominoType)
            self._rng.shuffle(bag)
            self._queue.extend(bag)

    def next_piece(self) -> TetrominoType:
        piece_type = self._queue.pop(0)
        self._refill()
        return piece_type

    def preview(self) -> tuple[TetrominoType, ...]:
        return tuple(self._queue[: self.PREVIEW_COUNT])
