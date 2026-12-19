# Falling Block AI

Falling Block AI is a Python desktop puzzle game for macOS and Windows. Play an endless run yourself or watch an autonomous agent tackle the same falling pieces.

**Status — Design in progress.** There is no playable build yet.

## How much is a preview worth?

Imagine a placement that clears a row now but leaves a hole beneath the stack. Would seeing the next piece change the decision?

Falling Block AI will compare three approaches to choosing a move.

| Agent | Decision |
| --- | --- |
| Random | Sample a reachable placement to establish a baseline. |
| Greedy | Score the board after each candidate move and choose the highest-rated result. |
| Lookahead | Consider how the next visible piece could fit after each move. |

The comparison will use repeatable piece sequences. Each agent must find a legal sequence of actions to reach its chosen placement. Spectator mode will show those actions at adjustable speed. Experiments will run without graphics and measure score, survival and time spent choosing moves.

## Planned first release

- Endless play with increasing speed, a piece preview, hold and a landing guide.
- A minimalist arcade interface with fullscreen support, music, sound effects and local high scores.
- Selectable agents and repeatable experiments using the same game rules as human play.

## Design notes

- [Release requirements](docs/requirements.md) define what a working release should demonstrate.
- [Game rules](docs/game-rules.md) describe how a turn works and which decisions still need playtesting.
