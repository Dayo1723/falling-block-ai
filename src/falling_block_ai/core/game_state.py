from falling_block_ai.core.board import Board
from falling_block_ai.core.game_observation import GameObservation
from falling_block_ai.core.piece_generator import PieceGenerator
from falling_block_ai.core.tetromino import GEOMETRY, Tetromino, TetrominoType


class GameState:
    def __init__(self, seed: int | None = None) -> None:
        self.board = Board()
        self.piece_generator = PieceGenerator(seed=seed)
        self.active_piece = self._spawn_piece(self.piece_generator.next_piece())
        self.held_piece: TetrominoType | None = None
        self.can_hold = True
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.gravity_elapsed_ms = 0
        self.lock_elapsed_ms = 0

    def _spawn_piece(self, piece_type: TetrominoType) -> Tetromino:
        geometry = GEOMETRY[piece_type]

        spawn_x = (Board.WIDTH - geometry.size) // 2
        spawn_y = Board.HIDDEN_ROWS - max(y for _, y in geometry.shape)

        return Tetromino(piece_type, (spawn_x, spawn_y))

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
        )
