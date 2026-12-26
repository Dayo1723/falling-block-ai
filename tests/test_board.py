import pytest

from falling_block_ai.core.board import Board
from falling_block_ai.core.tetromino import Tetromino, TetrominoType


def test_board_initialisation() -> None:
    board = Board()

    assert len(board._grid) == board.HEIGHT
    assert all(len(row) == board.WIDTH for row in board._grid)
    assert all(cell is None for row in board._grid for cell in row)


def test_board_rows_are_independent() -> None:
    board = Board()
    board._grid[0][0] = TetrominoType.T

    assert all(row[0] is None for row in board._grid[1:])


def test_board_instances_are_independent() -> None:
    board_1 = Board()
    board_2 = Board()

    board_1._grid[0][0] = TetrominoType.T

    assert board_2._grid[0][0] is None


@pytest.mark.parametrize(
    ("x", "y", "expected"),
    [
        (5, 10, True),
        (0, 0, True),
        (9, 23, True),
        (-1, 5, False),
        (10, 5, False),
        (5, -1, False),
        (5, 24, False),
    ],
)
def test_is_in_bounds(x: int, y: int, expected: bool) -> None:
    board = Board()

    assert board.is_in_bounds(x, y) is expected


def test_can_place_on_empty_board() -> None:
    board = Board()
    tetromino = Tetromino(TetrominoType.O, origin=(5, 13))

    assert board.can_place(tetromino)


def test_can_place_in_hidden_rows() -> None:
    board = Board()
    tetromino = Tetromino(TetrominoType.L, origin=(4, 0))

    assert board.can_place(tetromino)


@pytest.mark.parametrize(
    ("origin", "expected"),
    [
        ((0, 13), True),
        ((-1, 13), False),
        ((8, 13), True),
        ((9, 13), False),
        ((4, 0), True),
        ((4, -1), False),
        ((4, 22), True),
        ((4, 23), False),
    ],
)
def test_can_place_at_boundaries(origin: tuple[int, int], expected: bool) -> None:
    board = Board()
    tetromino = Tetromino(TetrominoType.O, origin=origin)

    assert board.can_place(tetromino) is expected


def test_cannot_place_overlapping_occupied_cell() -> None:
    board = Board()
    board._grid[10][4] = TetrominoType.T
    tetromino = Tetromino(TetrominoType.O, origin=(4, 10))

    assert not board.can_place(tetromino)


def test_can_place_adjacent_to_occupied_cell() -> None:
    board = Board()
    board._grid[10][3] = TetrominoType.T
    tetromino = Tetromino(TetrominoType.O, origin=(4, 10))

    assert board.can_place(tetromino)


def test_can_place_does_not_modify_board() -> None:
    board = Board()
    tetromino = Tetromino(TetrominoType.Z, origin=(4, 11))

    original_grid = [row.copy() for row in board._grid]

    board.can_place(tetromino)

    assert board._grid == original_grid


def test_snapshot_matches_board() -> None:
    board = Board()
    board._grid[7][5] = TetrominoType.L
    board._grid[13][3] = TetrominoType.Z

    snapshot = board.snapshot()

    assert len(snapshot) == Board.HEIGHT
    assert all(len(row) == Board.WIDTH for row in snapshot)
    assert snapshot[7][5] == TetrominoType.L
    assert snapshot[13][3] == TetrominoType.Z
    assert sum(cell is not None for row in snapshot for cell in row) == 2


def test_snapshot_is_immutable() -> None:
    board = Board()
    snapshot = board.snapshot()

    with pytest.raises(TypeError):
        snapshot[7] = snapshot[5]  # type: ignore[index]

    with pytest.raises(TypeError):
        snapshot[7][6] = TetrominoType.T  # type: ignore[index]


def test_snapshot_is_independent() -> None:
    board = Board()
    board._grid[6][4] = TetrominoType.O

    snapshot = board.snapshot()

    board._grid[6][4] = TetrominoType.L
    board._grid[14][5] = TetrominoType.O

    assert snapshot[6][4] == TetrominoType.O and snapshot[14][5] is None
