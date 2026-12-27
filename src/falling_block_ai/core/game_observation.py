from dataclasses import dataclass

from falling_block_ai.core.board import BoardSnapshot
from falling_block_ai.core.tetromino import Tetromino, TetrominoType


@dataclass(frozen=True)
class GameObservation:
    board: BoardSnapshot
    active_piece: Tetromino
    held_piece: TetrominoType | None
    can_hold: bool
    preview: tuple[TetrominoType, ...]
    score: int
    level: int
    lines_cleared: int
    gravity_elapsed_ms: int
    lock_elapsed_ms: int
    game_over: bool
