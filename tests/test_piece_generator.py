import pytest

from falling_block_ai.core.piece_generator import PieceGenerator
from falling_block_ai.core.tetromino import TetrominoType


def test_bag_contains_each_tetromino_once() -> None:
    generator = PieceGenerator(seed=42)

    for _ in range(10):
        bag = [generator.next_piece() for _ in range(len(TetrominoType))]
        assert set(bag) == set(TetrominoType)


def test_same_seed_produces_same_sequence() -> None:
    generator_1 = PieceGenerator(seed=42)
    generator_2 = PieceGenerator(seed=42)

    sequence_1 = [generator_1.next_piece() for _ in range(100)]
    sequence_2 = [generator_2.next_piece() for _ in range(100)]

    assert sequence_1 == sequence_2


def test_preview_does_not_consume_pieces() -> None:
    generator = PieceGenerator(seed=42)

    first_preview = generator.preview()
    second_preview = generator.preview()

    assert first_preview == second_preview


def test_preview_matches_upcoming_pieces() -> None:
    generator = PieceGenerator(seed=42)

    preview = generator.preview()
    actual_pieces = tuple(
        generator.next_piece() for _ in range(generator.PREVIEW_COUNT)
    )

    assert preview == actual_pieces


def test_preview_across_bag_boundary() -> None:
    generator = PieceGenerator(seed=42)

    for _ in range(len(TetrominoType) - 1):
        generator.next_piece()

    preview = generator.preview()
    actual_pieces = tuple(
        generator.next_piece() for _ in range(generator.PREVIEW_COUNT)
    )

    assert preview == actual_pieces


@pytest.mark.parametrize("preview_count", [0, 1, 3, 7, 15])
def test_configurable_preview_count(
    preview_count: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(PieceGenerator, "PREVIEW_COUNT", preview_count)
    generator = PieceGenerator(seed=42)

    for _ in range(30):
        generator.next_piece()
        assert len(generator.preview()) == preview_count
