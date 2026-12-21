# Game Rules

## Board

### Dimensions

The visible playing field consists of 10 columns and 20 rows.
These conventional dimensions provide a familiar gameplay
experience for players.

The logical board consists of 10 columns and 24 rows,
incorporating four additional hidden rows above the visible
playing field to accommodate piece spawning and rotation.

### Coordinate System

The origin `(0, 0)` is located at the top-left of the logical
board. Each cell is identified by a pair of integer
coordinates `(x, y)`.

| Axis | Represents | Positive direction | Valid range |
|------|------------|--------------------|-------------|
| x | Column | Right | 0–9 |
| y | Row | Down | 0–23 |

This convention allows coordinates to map directly to a
two-dimensional array using `board[y][x]`, avoiding the need
for negative indices when accessing hidden rows.

### Hidden Rows

The top four rows of the logical board (`y = 0–3`) are hidden
from the player. Four rows accommodate the maximum vertical
extent of any tetromino, achieved by the I tetromino.

Hidden rows participate in collision detection and follow
the same movement and rotation rules as visible rows.

If any locked cells remain within the hidden rows after a
piece locks and completed rows are cleared, the game ends.

## Piece Generation

### Tetrominoes

The game uses seven distinct tetrominoes, each consisting
of four equally sized squares connected along their edges.

The seven tetrominoes are I, J, L, O, S, T and Z. Each has
a predefined spawn orientation and set of rotational states.

### Randomisation

Pieces are generated using a seven-bag randomisation algorithm.

A bag containing one of each tetromino is randomly shuffled.
Pieces are drawn sequentially without replacement until the
bag is empty, at which point a new bag is generated and
shuffled.

This approach was selected over independent uniform
randomisation to limit prolonged piece shortages and
excessive repetition while maintaining unpredictability.

Seven-bag randomisation provides the following guarantees.

- Each tetromino appears exactly once per bag.
- At most 12 consecutive pieces can occur without a
  particular tetromino appearing.
- At most two identical tetrominoes can appear consecutively.

### Reproducibility

Piece generation uses a dedicated seeded pseudorandom number
generator, allowing identical piece sequences to be reproduced
using the same seed and generation algorithm.

This enables different AI agents to be evaluated against
identical piece sequences. Combined with recorded actions
and consistent gameplay settings, it also allows individual
games to be reproduced for testing and debugging.

The piece generator operates independently of any randomness
used by AI agents or other game components, preventing them
from influencing the generated piece sequence.

## Piece Spawning

Each tetromino spawns horizontally centred within the logical
board in its default orientation. Where perfect centring is
impossible, the piece is offset towards the left.

Pieces spawn with their lowest occupied row in the first
visible row of the board (`y = 4`). Any remaining occupied
rows extend into the hidden region.

If a piece cannot spawn in a valid position, the game ends.

## Piece Preview

The next three tetrominoes are displayed in the order in
which they will be drawn, allowing players to plan future
placements.

The preview queue is replenished whenever a piece is
consumed from it, maintaining a constant length of three
pieces during gameplay.

## Hold

Players may store a single tetromino in a hold slot for
later use.

- If the hold slot is empty, the active piece is stored
  and the next piece in the preview queue becomes active.
- If the hold slot is occupied, the active and held
  pieces are exchanged without consuming another piece
  from the preview queue.
- Retrieved pieces return to their default spawn position
  and orientation.
- Hold may only be used once per placement and becomes
  available again after the active piece locks.

All standard spawning and collision rules apply to pieces
retrieved from the hold slot.

## Gameplay Parity

Human players and AI agents operate under the same gameplay
rules and have access to the same actions and gameplay
information.

AI agents are subject to the same movement, rotation,
collision, gravity and locking constraints as human players.

AI agents cannot access future pieces beyond the visible
preview queue or inspect the internal state of the piece
generator.

## Movement

The active tetromino can move horizontally by one cell in
either direction or vertically downwards through gravity
and player input.

A movement is only applied if the resulting position is
valid. Invalid movements leave the active piece unchanged.

### Soft Drop

Soft drop temporarily increases the downward movement speed
of the active piece while the corresponding input is held.

### Hard Drop

Hard drop immediately moves the active piece to its lowest
reachable position within its current horizontal alignment
and orientation.

The piece locks immediately upon landing, bypassing the
standard lock delay.

## Collision Detection

A proposed piece state is valid if all four occupied cells
satisfy the following conditions.

- Each cell falls within the boundaries of the logical board.
- No cell overlaps a previously locked cell.

Boundary checks are performed before checking cell occupancy.

All movement, rotation, spawning and wall kick operations
use the same collision detection rules.

## Rotation

Tetrominoes support clockwise and anticlockwise rotation
in 90-degree increments around the geometric centre of
their local grid.

Rotational states are precomputed using integer coordinate
transformations and stored for subsequent use.

| Tetromino | Local grid | Rotation centre |
|-----------|------------|-----------------|
| I | 4 × 4 | (1.5, 1.5) |
| O | 2 × 2 | (0.5, 0.5) |
| J, L, S, T, Z | 3 × 3 | (1, 1) |

### Wall Kicks

If a rotation results in an invalid position, an ordered
sequence of positional offsets is tested to find a valid
alternative.

Offset sequences depend on the tetromino category and
rotation direction.

- The J, L, S, T and Z tetrominoes use single-cell
  adjustments.
- The I tetromino supports extended horizontal and vertical
  adjustments to accommodate its length.
- The O tetromino requires no positional adjustment.

Horizontal offset priorities are mirrored between clockwise
and anticlockwise rotations.

The first valid offset is applied. If no valid position
exists, the rotation is rejected and the original piece
state is preserved.

## Gravity and Level Progression

Gravity automatically moves the active tetromino downwards
by one cell at regular intervals, provided the resulting
position is valid.

The game begins at level 1. The level increases for every 10 rows cleared, regardless of how many rows are cleared simultaneously.

The interval between downward movements decreases
exponentially until a minimum interval is reached.

```math
t(L) = \max\left(50,\ 1000 \times 0.85^{L-1}\right)
```

The function uses the following parameters.

| Parameter | Value | Description |
|-----------|-------|-------------|
| $L$ | Variable | Current level |
| $t(L)$ | Variable | Gravity interval in milliseconds |
| Initial interval | 1,000 ms | Gravity interval at level 1 |
| Decay factor | 0.85 | Multiplier applied per level |
| Minimum interval | 50 ms | Lower bound on the gravity interval |

Each level increases the falling speed by approximately
17.65% until the minimum gravity interval is reached at
level 20, limiting the maximum falling speed under
gravity to 20 cells per second.

| Level | Interval (ms) | Cells per second |
|-------|---------------|------------------|
| 1     | 1000.00       | 1.00             |
| 5     | 522.01        | 1.92             |
| 10    | 231.62        | 4.32             |
| 15    | 102.77        | 9.73             |
| 20+   | 50.00         | 20.00            |

Values are rounded for display.

## Lock Delay

A tetromino is considered grounded when it cannot move
downwards by one cell without causing a collision.

Upon becoming grounded, a lock timer begins. The active
tetromino locks after accumulating 500 milliseconds of
grounded time.

- Successful movements and rotations do not reset the timer.
- Invalid movements and rotations do not affect the timer.
- The timer pauses if the tetromino becomes airborne again.
- The timer resumes when the tetromino becomes grounded.
- Hard drops bypass the lock delay and immediately lock
  the tetromino.
- Each newly spawned tetromino receives a fresh lock timer.

Once locked, the tetromino becomes part of the board and
any completed rows are cleared.

## Scoring

Points are awarded for completed rows, consecutive
row-clearing placements and accelerated drops.

### Row Clearing

Points awarded for simultaneously clearing rows increase
quadratically and scale with the current level.

| Rows cleared | Base points |
|--------------|-------------|
| 1 | 100 |
| 2 | 400 |
| 3 | 900 |
| 4 | 1,600 |

Base points are multiplied by the current level before
any level progression is applied.

### Drop Scoring

| Action | Points per cell |
|--------|-----------------|
| Natural gravity | 0 |
| Soft drop | 1 |
| Hard drop | 2 |

Drop points are independent of the current level.

### Combo Bonuses

A combo is achieved when consecutive piece placements
each clear at least one row.

The first clearing placement receives no combo bonus.
Each subsequent consecutive clearing placement increases
the bonus by 50 points, up to a maximum of 250 points,
before multiplication by the current level.

A placement that clears no rows resets the combo counter.

### Total Score

The points awarded for each placement are calculated as:

```math
S = L(100n^2 + 50\min(c,5)) + d_s + 2d_h
```

Where:

- $L$ is the level before the placement.
- $n$ is the number of rows cleared simultaneously.
- $c$ is the number of consecutive clearing placements following the first.
- $d_s$ is the number of cells travelled by soft drop.
- $d_h$ is the number of cells travelled by hard drop.

## Game Over

The game ends when either of the following conditions
is met:

- A newly spawned tetromino cannot be placed at its
  default spawn position without collision.
- Occupied cells remain within the hidden rows after
  a tetromino locks and completed rows are cleared.

The final score is recorded and the game-over screen
is displayed.
