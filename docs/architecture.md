# Software Architecture

## Overview

Falling Block AI uses a modular architecture that separates
game simulation, decision-making, presentation and persistence.

The architecture supports human gameplay, autonomous agents
and headless benchmarking through a shared game engine.

The primary design objectives are:

- High cohesion and low coupling.
- Independent testing of game mechanics.
- Extensibility through interchangeable AI agents.
- Reproducible simulations.
- Independence between game logic and graphical presentation.

## System Architecture

```mermaid
flowchart TD
    A[Application Controller] --> B[Human Controller]
    A --> C[AI Controller]
    A --> D[Renderer]
    A --> E[Persistence]

    B --> F[Game Actions]
    C --> F
    F --> G[Game Engine]

    G --> H[Game State]
    G --> I[Piece Generator]

    H --> D
    H --> J[Game Observation]

    J --> K[AI Agent]
    K -->|Request candidates| L[Move Generator]
    L -->|Candidate placements| K
    K -->|Selected placement| C

    M[Benchmark Runner] --> C
    M --> G
    M --> N[Performance Results]
```

## Project Structure

The application follows a source layout, with application
code contained within `src/falling_block_ai/`.

| Package | Responsibility |
|---|---|
| `core` | Game simulation, state representation and rules |
| `ai` | Move generation, heuristic evaluation and agent strategies |
| `ui` | Rendering, input handling, audio and graphical views |
| `assets` | Fonts, textures, icons and audio resources |

Application initialisation and persistence are managed
through separate top-level modules within the application
package.

Automated tests and benchmarking tools are maintained
outside the application package in `tests/` and
`benchmarks/` respectively.

### Dependency Constraints

- The core package remains independent of graphical frameworks.
- AI agents depend on the core simulation and remain
  independent of the user interface.
- Both graphical gameplay and headless benchmarking use
  the same game engine.
- Presentation-specific data is maintained separately
  from logical game state.

## Component Responsibilities

| Component | Responsibility |
|---|---|
| Application Controller | Coordinates graphical gameplay and application lifecycle |
| Game Engine | Enforces game rules and advances the simulation |
| Game State | Stores the current logical state of the game |
| Piece Generator | Generates reproducible piece sequences |
| Human Controller | Translates keyboard input into game actions |
| AI Controller | Executes action sequences selected by AI agents |
| AI Agent | Selects candidate placements according to its strategy |
| Move Generator | Discovers candidate placements and corresponding action sequences |
| Renderer | Displays the current game state |
| Persistence | Manages local settings and high scores |
| Benchmark Runner | Executes headless simulations and records performance metrics |

## Game Engine

The game engine is independent of the graphical framework.
It coordinates movement, rotation, gravity, holding, locking,
row clearing and scoring, delegating collision detection
and board operations to the board representation.

The engine is the sole authority responsible for modifying
the live game state.

Human and AI controllers interact with the engine through
a shared set of game actions. All actions are validated
before being applied.

## Game State

The game state is maintained separately from the game engine
and contains the information required to continue a simulation.

This includes:

- Locked board configuration.
- Active and held tetrominoes.
- Upcoming piece queue.
- Hold availability.
- Piece generator state.
- Score, level and cleared rows.
- Combo counter.
- Gravity and lock timers.
- Game-over status.

### State Mutability

A hybrid approach to mutability is used.

| Data | Representation |
|---|---|
| Live game state | Mutable |
| Board | Mutable |
| Active tetromino | Immutable |
| Piece definitions | Immutable |
| Rotation coordinates | Immutable |
| Wall kick tables | Immutable |
| AI observations | Immutable |

Frequently changing game state is mutable to reduce
unnecessary allocations. Immutable piece representations
allow proposed movements to be validated before replacing
the active piece.

## Board Representation

The logical board is represented using a two-dimensional
Python list containing 24 rows and 10 columns.

Cells are accessed using `board[y][x]`.

Empty cells are represented by zero. Occupied cells contain
a piece-type identifier, preserving the identity of the
tetromino that occupied each cell.

The active tetromino is stored separately from the board
until it locks. This simplifies collision detection and
prevents the piece from colliding with itself.

### Tetromino Representation

A single tetromino representation is shared across all
seven piece types.

| Attribute | Description |
|---|---|
| `piece_type` | Identifies the tetromino |
| `x` | Horizontal position of its local origin |
| `y` | Vertical position of its local origin |
| `rotation` | Current rotational state |

Absolute cell coordinates are calculated by adding the
piece's origin to its precomputed local cell coordinates.

## AI Architecture

AI agents implement a common decision-making interface,
allowing algorithms to be exchanged without modifying
the game engine.

This follows the Strategy design pattern.

### Agent Configurations

| Agent | Strategy | Search depth |
|---|---|---|
| Random | Random legal placement | N/A |
| Greedy | Heuristic search | 1 |
| Lookahead | Heuristic search | 2 |

Greedy and Lookahead share a configurable heuristic
search implementation, differing only in search depth.

Random is used exclusively as a benchmarking baseline.

### Game Observation

AI agents receive an immutable snapshot of the permitted
game state information, including:

- Board configuration.
- Active tetromino.
- Held tetromino and hold availability.
- Visible preview queue.
- Score, level and cleared rows.
- Combo counter.

Observations exclude the internal state of the
pseudorandom number generator, the remaining shuffled
bag and future pieces beyond the visible preview queue.

This prevents agents from modifying the live game state
or accessing privileged information.

### Move Generation

Candidate placements are generated using breadth-first
search (BFS).

Each node represents a geometric piece state, with legal
movements and rotations forming transitions between states.

| Data structure | Purpose |
|---|---|
| `deque` | Store states awaiting exploration |
| `dict` | Track discovered states, parent states and actions |
| `list` | Store reconstructed action sequences |

States are registered when added to the queue to prevent
duplicate exploration.

Action sequences are reconstructed by following parent
references from a target state to the initial state
and reversing the resulting sequence.

Each candidate placement contains the resulting tetromino
position, orientation and corresponding action sequence.

### Hold-Aware Move Generation

When hold is available, the move generator considers
two alternative starting states:

- The current active tetromino without using hold.
- The incoming tetromino following a hold action.

If the hold slot is occupied, the active and held
tetrominoes are exchanged. Otherwise, the next piece
is consumed from the preview queue.

Breadth-first search is performed independently for
each valid starting state. Action sequences generated
through the hold branch are prefixed with a hold action.

Both sets of candidate placements are made available
to the agent for evaluation and selection.

During multi-ply search, each hypothetical state
maintains its own hold slot, hold availability and
remaining known preview queue.

Hold becomes available again after each simulated
placement. Search branches cannot access unknown future
pieces beyond the original observation.

All hold operations are subject to the standard
spawning, collision and timing constraints.

### Timing Validation

The initial implementation separates geometric move
generation from timing validation.

Candidate placements are discovered without explicitly
modelling gravity and lock timers within the BFS state.

Selected action sequences are subsequently validated
through an independent simulation using the game engine's
movement, gravity and locking rules.

Invalid plans are rejected and alternative candidates
are considered.

This reduces search complexity while preserving gameplay
legality. However, some reachable placements may be
overlooked due to the simplified search representation.

### Hypothetical Simulations

AI agents evaluate candidate placements using a
copy-and-simulate approach.

Each hypothetical board is created by independently
copying its rows. Immutable cell identifiers and piece
definitions can safely be shared between copies.

Each search branch independently maintains the
simulation data required to evaluate subsequent
placements, including:

- Board configuration.
- Active and held tetrominoes.
- Hold availability.
- Remaining known preview queue.
- Scoring and progression information.

Hypothetical simulations cannot modify the live game
state, advance the live piece generator or interfere
with other search branches.

### Heuristic Search

Greedy and Lookahead agents share a recursive,
depth-limited search algorithm.

For each candidate placement, the agent simulates
the resulting game state and recursively explores
subsequent placements until the configured search
depth is reached or the game ends.

Candidate sequences are evaluated using accumulated
gameplay rewards and a heuristic evaluation of the
final board configuration.

The initial board evaluation considers:

- Aggregate height.
- Maximum height.
- Number of holes.
- Surface bumpiness.

Only the first placement of the selected sequence
is executed. The agent performs a new search after
each placement using an updated observation.

Heuristic features and weights will be evaluated
and refined through benchmarking.

## Simulation Timing

The game engine uses a fixed simulation timestep of
60 updates per simulated second.

Graphical gameplay advances the simulation according
to elapsed time, independently of rendering frequency.

Headless simulations execute the same updates without
real-time waiting, allowing accelerated benchmarking
while preserving consistent gameplay behaviour.

## Rendering

The renderer uses Arcade to display the game state,
including the board, active tetromino, upcoming pieces,
held piece and gameplay statistics.

Rendering is independent of game logic and cannot
modify the live game state.

## Persistence

High scores and user preferences are stored locally
using JSON.

Persistence is managed independently of the game engine
to avoid dependencies between simulation logic and
filesystem operations.

## Benchmarking

The benchmark runner executes repeated headless games
using the same game engine and AI agents as graphical
gameplay.

Agents are evaluated using equivalent piece generation
seeds and gameplay configurations.

Recorded metrics include:

- Final score.
- Rows cleared.
- Pieces placed.
- Decision time.
- Simulation duration.
- Termination reason.

## Future Considerations

Potential improvements will be evaluated through
profiling and experimental analysis.

- Timing-aware move generation.
- Alternative board representations, including bitboards.
- Search pruning and state caching.
- Alternative piece randomisation strategies.
- Automated heuristic weight optimisation.
