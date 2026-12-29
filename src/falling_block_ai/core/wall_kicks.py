from falling_block_ai.core.tetromino import TetrominoType

type KickOffsets = tuple[tuple[int, int], ...]
type KickTable = dict[tuple[int, int], KickOffsets]


I_KICKS: KickTable = {}
JLSTZ_KICKS: KickTable = {}


def kick_offsets(
    piece_type: TetrominoType, from_rotation: int, to_rotation: int
) -> KickOffsets:
    if piece_type == TetrominoType.I:
        return I_KICKS[(from_rotation, to_rotation)]

    if piece_type == TetrominoType.O:
        return ((0, 0),)

    return JLSTZ_KICKS[(from_rotation, to_rotation)]
