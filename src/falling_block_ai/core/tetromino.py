from __future__ import annotations

from dataclasses import dataclass, replace
from enum import Enum
from typing import cast

type Cell = tuple[int, int]
type Shape = tuple[Cell, Cell, Cell, Cell]
type Rotations = tuple[Shape, Shape, Shape, Shape]


class TetrominoType(Enum):
    I = "I"  # noqa: E741
    J = "J"
    L = "L"
    O = "O"  # noqa: E741
    S = "S"
    T = "T"
    Z = "Z"


@dataclass(frozen=True)
class PieceGeometry:
    size: int
    shape: Shape


GEOMETRY: dict[TetrominoType, PieceGeometry] = {
    TetrominoType.I: PieceGeometry(size=4, shape=((0, 1), (1, 1), (2, 1), (3, 1))),
    TetrominoType.J: PieceGeometry(size=3, shape=((0, 0), (0, 1), (1, 1), (2, 1))),
    TetrominoType.L: PieceGeometry(size=3, shape=((2, 0), (0, 1), (1, 1), (2, 1))),
    TetrominoType.O: PieceGeometry(size=2, shape=((0, 0), (1, 0), (0, 1), (1, 1))),
    TetrominoType.S: PieceGeometry(size=3, shape=((1, 0), (2, 0), (0, 1), (1, 1))),
    TetrominoType.T: PieceGeometry(size=3, shape=((1, 0), (0, 1), (1, 1), (2, 1))),
    TetrominoType.Z: PieceGeometry(size=3, shape=((0, 0), (1, 0), (1, 1), (2, 1))),
}


def _rotate_clockwise(shape: Shape, size: int) -> Shape:
    return cast(Shape, tuple((size - 1 - y, x) for x, y in shape))


def _generate_rotations(geometry: PieceGeometry) -> Rotations:
    r0 = geometry.shape
    r1 = _rotate_clockwise(r0, geometry.size)
    r2 = _rotate_clockwise(r1, geometry.size)
    r3 = _rotate_clockwise(r2, geometry.size)

    return (r0, r1, r2, r3)


ROTATIONS: dict[TetrominoType, Rotations] = {
    piece_type: _generate_rotations(geometry)
    for piece_type, geometry in GEOMETRY.items()
}


@dataclass(frozen=True)
class Tetromino:
    piece_type: TetrominoType
    origin: Cell
    rotation: int = 0

    def cells(self) -> Shape:
        origin_x, origin_y = self.origin
        shape = ROTATIONS[self.piece_type][self.rotation]

        return cast(
            Shape,
            tuple((x + origin_x, y + origin_y) for x, y in shape),
        )

    def translated(self, dx: int, dy: int) -> Tetromino:
        x, y = self.origin
        return replace(self, origin=(x + dx, y + dy))

    def rotated_clockwise(self) -> Tetromino:
        return replace(self, rotation=(self.rotation + 1) % 4)

    def rotated_anticlockwise(self) -> Tetromino:
        return replace(self, rotation=(self.rotation - 1) % 4)
