from collections.abc import Callable

import pytest

from falling_block_ai.core.board import Board
from falling_block_ai.core.game_engine import GameEngine
from falling_block_ai.core.piece_generator import PieceGenerator
from falling_block_ai.core.tetromino import Cell, Tetromino, TetrominoType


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


def test_hold_with_empty_slot() -> None:
    engine = GameEngine(seed=42)

    assert engine.state.held_piece is None

    active_piece_type = engine.state.active_piece.piece_type

    engine.state.active_piece = (
        engine.state.active_piece.rotated_clockwise().translated(2, 10)
    )
    preview_before_hold = engine.state.piece_generator.preview()
    engine.state.gravity_elapsed_ms = 300
    engine.state.lock_elapsed_ms = 100

    hold_success = engine.hold()

    assert hold_success is True
    assert engine.state.held_piece == active_piece_type
    assert engine.state.gravity_elapsed_ms == engine.state.lock_elapsed_ms == 0
    assert preview_before_hold[1:] == engine.state.piece_generator.preview()[:-1]
    assert engine.state.active_piece == engine._spawn_piece(
        engine.state.active_piece.piece_type
    )
    assert engine.state.active_piece.piece_type == preview_before_hold[0]
    assert engine.state.can_hold is False


def test_hold_swaps_with_held_piece() -> None:
    engine = GameEngine(seed=42)
    engine.hold()
    engine.state.can_hold = True
    engine.state.active_piece = (
        engine.state.active_piece.rotated_clockwise().translated(3, 7)
    )
    engine.state.gravity_elapsed_ms = 300
    engine.state.lock_elapsed_ms = 100
    original_active_piece_type = engine.state.active_piece.piece_type
    original_held_piece_type = engine.state.held_piece
    original_preview = engine.state.piece_generator.preview()

    hold_success = engine.hold()

    assert hold_success is True
    assert engine.state.active_piece.piece_type == original_held_piece_type
    assert engine.state.held_piece == original_active_piece_type
    assert engine.state.piece_generator.preview() == original_preview
    assert engine.state.gravity_elapsed_ms == engine.state.lock_elapsed_ms == 0
    assert engine.state.active_piece == engine._spawn_piece(
        engine.state.active_piece.piece_type
    )
    assert engine.state.can_hold is False


def test_second_hold_is_rejected() -> None:
    engine = GameEngine(seed=42)

    engine.hold()

    engine.state.active_piece = (
        engine.state.active_piece.rotated_clockwise().translated(2, 10)
    )
    engine.state.gravity_elapsed_ms = 300
    engine.state.lock_elapsed_ms = 100

    original_active_piece = engine.state.active_piece
    original_held_piece_type = engine.state.held_piece
    original_preview = engine.state.piece_generator.preview()

    second_hold_success = engine.hold()

    assert second_hold_success is False
    assert engine.state.active_piece == original_active_piece
    assert engine.state.held_piece == original_held_piece_type
    assert engine.state.piece_generator.preview() == original_preview
    assert engine.state.gravity_elapsed_ms == 300
    assert engine.state.lock_elapsed_ms == 100
    assert engine.state.can_hold is False


def test_blocked_spawn_after_hold_ends_game() -> None:
    engine = GameEngine(seed=42)

    engine.state.board._grid[Board.HIDDEN_ROWS] = [TetrominoType.I] * Board.WIDTH

    hold_success = engine.hold()

    assert hold_success is True
    assert engine.state.game_over is True

    engine.state.can_hold = True

    assert engine.hold() is False


@pytest.mark.parametrize(
    ("move", "expected_origin"),
    [
        (GameEngine.move_left, (3, 10)),
        (GameEngine.move_right, (5, 10)),
        (GameEngine.move_down, (4, 11)),
    ],
)
def test_successful_move(
    move: Callable[[GameEngine], bool], expected_origin: Cell
) -> None:
    engine = GameEngine(seed=42)
    engine.state.active_piece = Tetromino(TetrominoType.O, origin=(4, 10))
    engine.state.gravity_elapsed_ms = 300
    engine.state.lock_elapsed_ms = 100

    move_success = move(engine)

    assert move_success is True
    assert engine.state.active_piece == Tetromino(TetrominoType.O, expected_origin)
    assert engine.state.gravity_elapsed_ms == 300
    assert engine.state.lock_elapsed_ms == 100


@pytest.mark.parametrize(
    ("move", "starting_origin"),
    [
        (GameEngine.move_left, (0, 10)),
        (GameEngine.move_right, (8, 10)),
        (GameEngine.move_down, (4, 22)),
    ],
)
def test_move_blocked_by_boundary(
    move: Callable[[GameEngine], bool], starting_origin: Cell
) -> None:
    engine = GameEngine(seed=42)
    engine.state.active_piece = Tetromino(TetrominoType.O, origin=starting_origin)

    move_success = move(engine)

    assert move_success is False
    assert engine.state.active_piece == Tetromino(
        TetrominoType.O, origin=starting_origin
    )


def test_move_blocked_by_locked_cell() -> None:
    engine = GameEngine(seed=42)
    engine.state.active_piece = Tetromino(TetrominoType.O, origin=(4, 10))
    engine.state.board._grid[10][3] = TetrominoType.O

    move_success = engine.move_left()

    assert move_success is False
    assert engine.state.active_piece == Tetromino(TetrominoType.O, origin=(4, 10))


def test_move_after_game_over_is_rejected() -> None:
    engine = GameEngine(seed=42)
    engine.state.active_piece = Tetromino(TetrominoType.O, origin=(4, 10))

    engine.state.game_over = True

    move_success = engine.move_left()

    assert move_success is False
    assert engine.state.active_piece == Tetromino(TetrominoType.O, origin=(4, 10))


@pytest.mark.parametrize(
    ("rotate", "expected_rotation_index"),
    [
        (GameEngine.rotate_clockwise, 1),
        (GameEngine.rotate_anticlockwise, 3),
    ],
)
def test_successful_rotation(
    rotate: Callable[[GameEngine], bool], expected_rotation_index: int
) -> None:
    engine = GameEngine(seed=42)
    engine.state.active_piece = Tetromino(TetrominoType.T, origin=(4, 8), rotation=0)
    engine.state.gravity_elapsed_ms = 300
    engine.state.lock_elapsed_ms = 100

    rotation_success = rotate(engine)

    assert rotation_success is True
    assert engine.state.active_piece == Tetromino(
        TetrominoType.T, origin=(4, 8), rotation=expected_rotation_index
    )
    assert engine.state.gravity_elapsed_ms == 300
    assert engine.state.lock_elapsed_ms == 100


@pytest.mark.parametrize(
    ("rotate"),
    [
        GameEngine.rotate_clockwise,
        GameEngine.rotate_anticlockwise,
    ],
)
def test_blocked_rotation_fails(rotate: Callable[[GameEngine], bool]) -> None:
    engine = GameEngine(seed=42)
    engine.state.board._grid[12][4] = TetrominoType.O
    engine.state.active_piece = Tetromino(TetrominoType.T, origin=(3, 10), rotation=0)
    engine.state.gravity_elapsed_ms = 300
    engine.state.lock_elapsed_ms = 100

    rotation_success = rotate(engine)

    assert rotation_success is False
    assert engine.state.active_piece == Tetromino(
        TetrominoType.T, origin=(3, 10), rotation=0
    )
    assert engine.state.gravity_elapsed_ms == 300
    assert engine.state.lock_elapsed_ms == 100


def test_rotation_fails_after_game_over() -> None:
    engine = GameEngine(seed=42)
    engine.state.game_over = True
    original_piece = engine.state.active_piece

    rotation_success = engine.rotate_clockwise()

    assert engine.state.active_piece == original_piece
    assert rotation_success is False
