import pytest

from falling_block_ai.core.game_state import GameState
from falling_block_ai.core.piece_generator import PieceGenerator
from falling_block_ai.core.tetromino import Cell, TetrominoType


def test_game_state_initialisation() -> None:
    state = GameState(seed=42)

    assert all(cell is None for row in state.board.snapshot() for cell in row)
    assert state.held_piece is None
    assert state.can_hold is True
    assert state.score == 0
    assert state.level == 1
    assert state.lines_cleared == 0
    assert state.lock_elapsed_ms == state.gravity_elapsed_ms == 0


def test_initial_active_piece() -> None:
    state = GameState(seed=42)
    generator = PieceGenerator(seed=42)

    assert state.active_piece.piece_type == generator.next_piece()
    assert state.piece_generator.preview() == generator.preview()


@pytest.mark.parametrize(
    ("piece_type", "expected_origin"),
    [
        (TetrominoType.I, (3, 3)),
        (TetrominoType.J, (3, 3)),
        (TetrominoType.L, (3, 3)),
        (TetrominoType.O, (4, 3)),
        (TetrominoType.S, (3, 3)),
        (TetrominoType.T, (3, 3)),
        (TetrominoType.Z, (3, 3)),
    ],
)
def test_spawn_position(piece_type: TetrominoType, expected_origin: Cell) -> None:
    state = GameState(seed=42)
    piece = state._spawn_piece(piece_type)

    assert piece.origin == expected_origin
    assert piece.rotation == 0
    assert piece.piece_type == piece_type
