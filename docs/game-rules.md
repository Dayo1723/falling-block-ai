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

The origin (0, 0) is located at the top-left of the logical board.
Each cell is identified by a pair of integer coordinates (x, y).

| Axis | Represents | Positive direction | Valid range |
|------|------------|--------------------|-------------|
| x | Column | Right | 0–9 |
| y | Row | Down | 0–23 |

This convention allows coordinates to map directly to a
two-dimensional array using `board[y][x]`, avoiding the need
for negative indices when accessing hidden rows.

### Hidden Rows

The top four rows of the logical board (y = 0–3) are hidden
from the player. Four rows accommodate the maximum vertical
extent of any tetromino, achieved by the I tetromino.

Hidden rows participate in collision detection and follow the
same movement and rotation rules as visible rows.

If any occupied cells remain within the hidden rows after a
piece locks and completed rows are cleared, the game ends.
