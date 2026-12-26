from dataclasses import FrozenInstanceError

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


def test_observation_matches_state() -> None:
    state = GameState(seed=42)
    state.score = 1500
    state.level = 3
    state.lines_cleared = 24
    state.held_piece = TetrominoType.T
    state.can_hold = False
    state.gravity_elapsed_ms = 250
    state.lock_elapsed_ms = 100

    observation = state.observe()

    assert observation.board == state.board.snapshot()
    assert observation.active_piece == state.active_piece
    assert observation.held_piece == state.held_piece
    assert observation.can_hold == state.can_hold
    assert observation.preview == state.piece_generator.preview()
    assert observation.score == state.score
    assert observation.level == state.level
    assert observation.lines_cleared == state.lines_cleared
    assert observation.gravity_elapsed_ms == state.gravity_elapsed_ms
    assert observation.lock_elapsed_ms == state.lock_elapsed_ms


def test_observation_is_immutable() -> None:
    state = GameState(seed=42)
    observation = state.observe()

    with pytest.raises(FrozenInstanceError):
        observation.score = 100  # type: ignore[misc]


def test_observation_is_independent() -> None:
    state = GameState(seed=42)

    original_piece = state.active_piece
    original_preview = state.piece_generator.preview()

    observation = state.observe()

    state.score = 500
    state.held_piece = TetrominoType.T
    state.can_hold = False
    state.board._grid[10][5] = TetrominoType.L
    state.active_piece = state._spawn_piece(state.piece_generator.next_piece())

    assert observation.score == 0
    assert observation.held_piece is None
    assert observation.can_hold is True
    assert observation.board[10][5] is None
    assert observation.active_piece == original_piece
    assert observation.preview == original_preview


def test_observation_limits_preview() -> None:
    state = GameState(seed=42)
    observation = state.observe()

    assert len(observation.preview) == PieceGenerator.PREVIEW_COUNT
    assert observation.preview == state.piece_generator.preview()
    assert not hasattr(observation, "piece_generator")


def test_observe_does_not_consume_pieces() -> None:
    state = GameState(seed=42)

    original_preview = state.piece_generator.preview()

    for _ in range(10):
        state.observe()

    assert state.piece_generator.preview() == original_preview
