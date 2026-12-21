# First release requirements

**Review draft** · [Overview](../README.md) · [Game rules](game-rules.md)

The first release should support one complete endless game, whether a person or an agent controls it. The checks below describe intended behaviour. None has been run yet.

## Release checks

| ID | Requirement | Acceptance check |
| --- | --- | --- |
| R1 | Launch on macOS and Windows | On each platform, open a packaged build without an IDE or separate Python installation. Start a run, return to the menu and quit. |
| R2 | Play an endless run | Move, rotate, hold and drop pieces. Confirm that the landing guide matches a hard drop, blocked moves leave the board intact, and a completed row clears. |
| R3 | Show progress | Display score, level, cleared rows, held piece and preview. Cross a level threshold and verify that gravity speeds up. |
| R4 | Control the session | Pause while a piece is grounded. Resume with the same time left before locking. Restart with a fresh board, score and hold slot. |
| R5 | Retain personal bests | Finish a human run and relaunch. The best score persists. A lower score or an AI run cannot replace it. Missing or invalid save data must allow a new game. |
| R6 | Support desktop presentation | Switch between windowed and fullscreen mid-run. The board keeps square cells, all controls remain visible and the run continues from the same state. |
| R7 | Provide audio | Hear looping music and distinct effects for locking and clearing. Proposed settings allow each channel to be muted independently. |
| R8 | Watch an agent | Verify that only Greedy and Lookahead are selectable. Start a run with each agent. Change playback speed and verify that the same recorded actions produce the same board and score. |
| R9 | Enforce legal moves | Replay an agent's actions through the same rules used for human input. Reject a placement if the piece locks before the required actions finish. |
| R10 | Compare agents | Run Random, Greedy and Lookahead without a window on the same list of piece seeds. Record agent settings, seeds, score, pieces locked, rows cleared, stop reason and decision times. |

## Engineering checks

- Run automated tests for collisions, rotation near walls, hold limits, locking, scoring and game over without opening a window.
- Replay a fixed piece seed and timed input sequence with and without graphics. Compare the board, score and next piece after every lock. Use separate randomness for agent choices.
- Add a trial agent using the existing action interface without editing the rules.
- Target 60 frames per second during play. Record frame times and check pause responsiveness during lookahead on both target systems. Choose reference hardware and pass thresholds before claiming performance.

## Scope if time runs short

Protect complete human play, the desktop experience and a working comparison between random and greedy agents. If lookahead threatens the release, discuss deferring it first. Keep the preview available to the player.

Additional modes, multiplayer, advanced scoring, configurable keys, automated weight tuning and a graphical benchmark dashboard can wait.

## Experiment to agree

Compare greedy and lookahead with identical evaluation weights, visible information and move rules. Use the same piece seeds for each pair. Report paired score differences, survival and decision time. Set a common piece limit before testing and flag capped runs separately. A capped run measures score within a budget and cannot establish eventual survival time.
