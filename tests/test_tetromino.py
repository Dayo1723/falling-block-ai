from dataclasses import FrozenInstanceError

import pytest

from falling_block_ai.core.tetromino import Tetromino, TetrominoType


@pytest.mark.parametrize("piece_type", list(TetrominoType))
@pytest.mark.parametrize("rotation", range(4))
def test_four_distinct_cells(piece_type: TetrominoType, rotation: int) -> None:
    tetromino = Tetromino(piece_type, (0, 0), rotation=rotation)
    occupied_cells = set(tetromino.cells())
    assert len(occupied_cells) == 4


def test_absolute_coordinates() -> None:
    tetromino = Tetromino(TetrominoType.T, (3, 4))
    expected_coordinates = {(4, 4), (3, 5), (4, 5), (5, 5)}
    assert set(tetromino.cells()) == expected_coordinates


@pytest.mark.parametrize("piece_type", list(TetrominoType))
def test_translation(piece_type: TetrominoType) -> None:
    original = Tetromino(piece_type, (3, 4), rotation=1)

    moved = original.translated(-2, 3)

    assert moved == Tetromino(piece_type, (1, 7), rotation=1)
    assert original == Tetromino(piece_type, (3, 4), rotation=1)


@pytest.mark.parametrize("piece_type", list(TetrominoType))
def test_full_rotation_cycle(piece_type: TetrominoType) -> None:
    original = Tetromino(piece_type, (3, 3))
    rotated = original

    for _ in range(4):
        rotated = rotated.rotated_clockwise()

    assert original == rotated


@pytest.mark.parametrize("piece_type", list(TetrominoType))
@pytest.mark.parametrize("rotation", range(4))
def test_inverse_rotations(piece_type: TetrominoType, rotation: int) -> None:
    original = Tetromino(piece_type, (4, 5), rotation=rotation)

    assert original.rotated_clockwise().rotated_anticlockwise() == original
    assert original.rotated_anticlockwise().rotated_clockwise() == original


def test_clockwise_rotation_geometry() -> None:
    tetromino = Tetromino(TetrominoType.T, (0, 0))
    expected_coordinates = {(1, 0), (1, 1), (2, 1), (1, 2)}

    assert set(tetromino.rotated_clockwise().cells()) == expected_coordinates


def test_tetromino_is_immutable() -> None:
    tetromino = Tetromino(TetrominoType.Z, (1, 3))

    with pytest.raises(FrozenInstanceError):
        tetromino.origin = (3, 5)  # type: ignore[misc]
