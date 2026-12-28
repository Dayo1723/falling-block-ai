from falling_block_ai.core.board import Board
from falling_block_ai.core.game_observation import GameObservation
from falling_block_ai.core.piece_generator import PieceGenerator
from falling_block_ai.core.tetromino import Tetromino, TetrominoType


class GameState:
    def __init__(
        self,
        piece_generator: PieceGenerator,
        active_piece: Tetromino,
    ) -> None:
        self.board = Board()
        self.piece_generator = piece_generator

        self.active_piece = active_piece
        self.held_piece: TetrominoType | None = None
        self.can_hold = True

        self.score = 0
        self.level = 1
        self.lines_cleared = 0

        self.gravity_elapsed_ms = 0
        self.lock_elapsed_ms = 0

        self.game_over = False

    def observe(self) -> GameObservation:
        return GameObservation(
            board=self.board.snapshot(),
            active_piece=self.active_piece,
            held_piece=self.held_piece,
            can_hold=self.can_hold,
            preview=self.piece_generator.preview(),
            score=self.score,
            level=self.level,
            lines_cleared=self.lines_cleared,
            gravity_elapsed_ms=self.gravity_elapsed_ms,
            lock_elapsed_ms=self.lock_elapsed_ms,
            game_over=self.game_over,
        )
