from dataclasses import FrozenInstanceError

import pytest

from falling_block_ai.core.game_state import GameState
from falling_block_ai.core.piece_generator import PieceGenerator
from falling_block_ai.core.tetromino import Tetromino, TetrominoType


@pytest.fixture
def state() -> GameState:
    generator = PieceGenerator(seed=42)
    piece = Tetromino(TetrominoType.T, origin=(3, 3))
    return GameState(generator, piece)


def test_game_state_initialisation(state: GameState) -> None:
    assert all(cell is None for row in state.board.snapshot() for cell in row)
    assert state.held_piece is None
    assert state.can_hold is True
    assert state.score == 0
    assert state.level == 1
    assert state.lines_cleared == 0
    assert state.lock_elapsed_ms == state.gravity_elapsed_ms == 0
    assert state.game_over is False


def test_observation_matches_state(state: GameState) -> None:
    state.score = 1500
    state.level = 3
    state.lines_cleared = 24
    state.held_piece = TetrominoType.T
    state.can_hold = False
    state.gravity_elapsed_ms = 250
    state.lock_elapsed_ms = 100
    state.game_over = True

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
    assert observation.game_over == state.game_over


def test_observation_is_immutable(state: GameState) -> None:
    observation = state.observe()

    with pytest.raises(FrozenInstanceError):
        observation.score = 100  # type: ignore[misc]


def test_observation_is_independent(state: GameState) -> None:
    original_piece = state.active_piece
    original_preview = state.piece_generator.preview()

    observation = state.observe()

    state.score = 500
    state.held_piece = TetrominoType.T
    state.can_hold = False
    state.board._grid[10][5] = TetrominoType.L
    state.active_piece = state.active_piece.rotated_clockwise()
    state.piece_generator.next_piece()

    assert observation.score == 0
    assert observation.held_piece is None
    assert observation.can_hold is True
    assert observation.board[10][5] is None
    assert observation.active_piece == original_piece
    assert observation.preview == original_preview


def test_observation_limits_preview(state: GameState) -> None:
    observation = state.observe()

    assert len(observation.preview) == PieceGenerator.PREVIEW_COUNT
    assert observation.preview == state.piece_generator.preview()
    assert not hasattr(observation, "piece_generator")


def test_observe_does_not_consume_pieces(state: GameState) -> None:
    original_preview = state.piece_generator.preview()

    for _ in range(10):
        state.observe()

    assert state.piece_generator.preview() == original_preview
