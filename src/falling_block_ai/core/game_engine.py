from secrets import randbits

from falling_block_ai.core.board import Board
from falling_block_ai.core.game_state import GameState
from falling_block_ai.core.piece_generator import PieceGenerator
from falling_block_ai.core.tetromino import GEOMETRY, Tetromino, TetrominoType


class GameEngine:
    def __init__(self, seed: int | None = None) -> None:
        self.seed = randbits(63) if seed is None else seed

        generator = PieceGenerator(seed=self.seed)
        active_piece = self._spawn_piece(generator.next_piece())

        self.state = GameState(
            piece_generator=generator,
            active_piece=active_piece,
        )

    @staticmethod
    def _spawn_piece(piece_type: TetrominoType) -> Tetromino:
        geometry = GEOMETRY[piece_type]

        spawn_x = (Board.WIDTH - geometry.size) // 2
        spawn_y = Board.HIDDEN_ROWS - max(y for _, y in geometry.shape)

        return Tetromino(piece_type, (spawn_x, spawn_y))

    def hold(self) -> bool:
        if self.state.game_over or not self.state.can_hold:
            return False

        outgoing_type = self.state.active_piece.piece_type

        if self.state.held_piece is None:
            incoming_type = self.state.piece_generator.next_piece()
        else:
            incoming_type = self.state.held_piece

        self.state.held_piece = outgoing_type
        self.state.active_piece = self._spawn_piece(incoming_type)

        self.state.gravity_elapsed_ms = 0
        self.state.lock_elapsed_ms = 0
        self.state.can_hold = False

        self.state.game_over = not self.state.board.can_place(self.state.active_piece)

        return True

    def _try_place(self, candidate: Tetromino) -> bool:
        if not self.state.game_over and self.state.board.can_place(candidate):
            self.state.active_piece = candidate
            return True

        return False

    def move_left(self) -> bool:
        new_tetromino = self.state.active_piece.translated(-1, 0)
        return self._try_place(new_tetromino)

    def move_right(self) -> bool:
        new_tetromino = self.state.active_piece.translated(1, 0)
        return self._try_place(new_tetromino)

    def move_down(self) -> bool:
        new_tetromino = self.state.active_piece.translated(0, 1)
        return self._try_place(new_tetromino)

    def rotate_clockwise(self) -> bool:
        new_tetromino = self.state.active_piece.rotated_clockwise()
        return self._try_place(new_tetromino)

    def rotate_anticlockwise(self) -> bool:
        new_tetromino = self.state.active_piece.rotated_anticlockwise()
        return self._try_place(new_tetromino)
