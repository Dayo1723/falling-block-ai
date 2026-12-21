# User interface design

Falling Block AI keeps the board in the same position for human play and AI spectating. The mockups illustrate the intended layout. The [game rules](game-rules.md) define the board dimensions, piece geometry and landing positions.

## Visual style

- Dark charcoal backgrounds and faint grid lines keep the falling piece easy to track.
- Mint green highlights the current selection. A tick or pointer also marks the selected option.
- Warm off-white pixel lettering displays headings and scores. Longer descriptions use a plain sans-serif font.
- Tiles use a subtle texture and a small highlight in the upper-left corner. Cells stay square in windowed and fullscreen modes.

Each piece keeps its colour on the board, in Hold, in the preview queue and on the main menu. This table takes precedence where a mockup differs.

| Piece | Colour |
| --- | --- |
| I | Orange |
| J | Lime green |
| L | Blue |
| O | Yellow |
| S | Coral red |
| T | Mint green |
| Z | Purple |

## Main Menu

**Play** starts an endless game. **Watch AI** opens agent selection. Decorative pieces fall beside the menu, leaving the controls unobstructed.

![Main menu with Play highlighted and falling pieces on the right](images/main-menu.png)

## Gameplay

The held piece, score, level and cleared lines sit to the left of the board. The next three pieces appear on the right. A faint outline shows where a hard drop would land.

![Gameplay with a landing outline below the active piece](images/gameplay.png)

## AI Selection

Choose **Greedy** to evaluate one placement at a time or **Lookahead** to consider the following placement too. **Watch AI** starts the selected agent. Random is reserved for benchmarks.

![Greedy and Lookahead cards with Greedy selected](images/ai-selection.png)

## AI Spectator

The right panel identifies the agent and controls playback speed. While paused, **Step** advances to the next piece lock and pauses again. Playback speed leaves simulated gravity and lock delay unchanged.

![Spectator view with playback speed, pause and step controls](images/ai-spectator.png)

## Settings

Adjust master, music and sound effects volume, toggle fullscreen or the ghost piece, and review the keyboard controls. Preferences persist between sessions. The key bindings shown are provisional.

![Audio sliders, display toggles and keyboard reference](images/settings.png)

## Pause

Pausing freezes the simulation, including gravity and lock timers. Opening Settings keeps the game paused. **Resume** continues the current run, **Restart** begins a fresh run and **Main Menu** exits the run.

![Pause overlay with Resume selected](images/pause.png)

## Game Over

Show the final score, level and lines cleared. Only human runs can earn **New Best**. Spectator results show the agent name instead and offer **Watch Again**.

![Game over showing a new personal best and Play Again](images/game-over.png)
