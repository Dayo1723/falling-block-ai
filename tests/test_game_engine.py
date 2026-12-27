import pytest

from falling_block_ai.core.game_engine import GameEngine
from falling_block_ai.core.piece_generator import PieceGenerator
from falling_block_ai.core.tetromino import Cell, TetrominoType


def test_initial_active_piece() -> None:
    engine = GameEngine(seed=42)
    generator = PieceGenerator(seed=42)

    assert engine.state.active_piece.piece_type == generator.next_piece()
    assert engine.state.piece_generator.preview() == generator.preview()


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
    piece = GameEngine._spawn_piece(piece_type)

    assert piece.origin == expected_origin
    assert piece.rotation == 0
    assert piece.piece_type == piece_type
