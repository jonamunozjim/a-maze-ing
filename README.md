*This project has been created as part of the 42 curriculum by jmunoz-j, apaniagu.*

<div align="right">
  <strong>Languages:</strong>
  <a href="README.md">English</a> ｜ 
  <a href="README_es.md">Español</a>
</div>

# A-Maze-Ing

## Description

**A-Maze-Ing** is a maze generator, shortest-path solver, and interactive terminal visualizer written in Python (`3.10+`). It reads maze parameters from a configuration file, generates either a perfect maze (single unique path between entry and exit) or a playable board with loops (Pac-Man style), exports the grid in hexadecimal wall encoding along with the entry, exit, and shortest path, and renders the result interactively in the terminal.

The core generation and pathfinding logic is isolated inside a reusable `mazegen` package so it can be built, installed via `pip`, and imported into other projects, while `a_maze_ing.py` orchestrates CLI validation, configuration parsing, warning/error handling, output writing, and the interactive menu.

## Instructions

### 1. Environment & Dependencies

Create and activate a virtual environment, then install the package in editable mode together with `flake8`, `mypy`, and `build`:

```bash
make venv
source venv/bin/activate
make install
```

> **Packaging Note (`pyproject.toml`):** `project.license` is configured as a string (`"MIT"`) alongside `license-files = ["LICENSE.md"]` to stay compatible with modern `setuptools` validation during `make install` and `make build`.

### 2. Running the Program

Run the entry point with a configuration file argument (a default `config.txt` is provided in the repository):

```bash
make run
# or directly:
python3 a_maze_ing.py config.txt
```

### 3. Debugging, Linting, and Cleaning

```bash
make debug        # Run under pdb with config.txt
make lint         # Run flake8 and mypy checks
make lint-strict  # Run flake8 and mypy --strict
make clean        # Remove cache, bytecode, and build artifacts
```

### 4. Building the `mazegen` Package

Build the distributable wheel and source archive (`mazegen-*.whl` / `mazegen-*.tar.gz`) from the repository root:

```bash
make build
```

### 5. Interactive Controls & Features

- **Main Menu (`a_maze_ing.py`):**
  - `1`: Re-generate a new maze with a new random seed.
  - `2`: Show or hide the shortest path (`· ` markers) on the grid.
  - `3`: Switch generation mode between single-path (`PERFECT=True`) and looped board (`PERFECT=False`, Pac-Man mode).
  - `4`: Rotate wall colors (`31`–`36` ANSI color codes).
  - `5`: Open the theme selector submenu (`1. Retro Terminal`, `2. Galaxy`, `3. Space Invaders`) with input validation.
  - `6`: Enter playable mode (`W` up, `S` down, `A` left, `D` right, `0` exit back to menu), including a celebratory animation on reaching the exit.
  - `7`: Quit the program and restore terminal screen/cursor state.
- **Warnings & Error Streams:** Generation notices (such as a grid being too small for the centered `"42"` pattern or overlapping entry/exit cells) are collected in `MazeGenerator.warning` after `generate()` and surfaced via `print_warning`, while fatal errors in `exit_with_error` are written to `sys.stderr`.

## Configuration File Format

The configuration file uses one `KEY=VALUE` pair per line. Empty lines and lines starting with `#` are ignored (inline `#` comments and duplicate or unknown keys raise errors).

### Mandatory Keys

| Key | Description | Example |
| :--- | :--- | :--- |
| `WIDTH` | Maze width in number of cells (positive integer) | `WIDTH=10` |
| `HEIGHT` | Maze height in number of cells (positive integer) | `HEIGHT=10` |
| `ENTRY` | Entry cell coordinates `x,y` within bounds and distinct from `EXIT` | `ENTRY=1,3` |
| `EXIT` | Exit cell coordinates `x,y` within bounds and distinct from `ENTRY` | `EXIT=2,3` |
| `OUTPUT_FILE` | Output file path where the hex grid and solution are written | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | `True` for a single-path maze or `False` for a looped playable board | `PERFECT=False` |

### Optional Keys

- `SEED`: Integer seed for reproducible random generation (if omitted, a random seed is generated).

## Maze Generation Algorithm

- **Chosen algorithm:** Recursive backtracker (randomized depth-first tree carving over a bitmask grid where bits `1`, `2`, `4`, and `8` represent closed `NORTH`, `EAST`, `SOUTH`, and `WEST` walls) to build a spanning tree, followed by loop-carving and dead-end reduction in non-perfect (`Pac-Man`) mode, plus Breadth-First Search (`BFS`) to compute the shortest path from entry to exit.

- **Why we chose it:** Recursive backtracker naturally produces a connected single-path maze when `PERFECT=True` while respecting pre-blocked cells for the centered `"42"` pattern (when dimensions are at least `9` wide by `7` tall and do not collide with entry/exit). When `PERFECT=False`, opening passages at corners/center, adding random loops, and breaking 3-wall dead-ends creates multi-route connectivity while rolling back any wall opening that would create an open $3 \times 3$ area.

## Code Reusability (`mazegen`)

Reusable maze generation and solving module.

### Installation

Install the built package (`.whl` or `.tar.gz`) or install in editable mode from the repository:

```bash
# Install from the built wheel package
pip install mazegen-1.0.0-py3-none-any.whl

# Or install from the source distribution
pip install mazegen-1.0.0.tar.gz

# Or install in editable mode for local development
pip install -e .
```

### Quick Usage

Import the generator and solver components in your Python project:

```python
from mazegen import MazeGenerator, MazeSolver

# Example initialization (adjust parameters to match your API)
generator = MazeGenerator(width=20, height=20)
maze = generator.generate()

solver = MazeSolver(maze)
solution = solver.solve()
```

### Building from Source

To build the distribution files (`.whl` and `.tar.gz`) locally using Python's standard `build` module:

```bash
pip install build
python3 -m build
```

The generated artifacts will be placed in the `dist/` directory.

See `LICENSE.md` at the repository root for reuse and distribution terms.

## Visual Grid and Playable Mode (`visualizer.py`)

- **Grid expansion (`maze_grid` to `visual_grid`):** The logical `width x height` bitmask grid (`maze_grid`) is expanded into a `(2 * height + 1) x (2 * width + 1)` character grid (`visual_grid`). Each logical cell `(x, y)` maps to odd coordinates `(2 * x + 1, 2 * y + 1)`, while adjacent intermediate positions represent walls or open passages according to the cell's `NORTH`, `EAST`, `SOUTH`, and `WEST` bits, alongside entry, exit, `"42"` cells, and shortest-path markers (`· `) when enabled.
- **Playable mode updates:** When `playable` is active, the player icon starts at the entry cell and moves with `W`, `A`, `S`, and `D` across valid open passages. On each step, the previous cell's saved content (`prev_cell`) is restored, the destination cell's existing symbol is backed up into `prev_cell`, the player icon is drawn at the new position, and reaching the exit triggers the completion animation.

## Architecture

```mermaid
flowchart TD
    subgraph CFG["1. Input & Configuration"]
        C1["config.txt<br/>KEY=VALUE"] --> C2["config_parser.py<br/>Validates WIDTH, HEIGHT, ENTRY,<br/>EXIT, OUTPUT, PERFECT, SEED"]
    end

    subgraph ORCH["2. CLI Orchestrator: a_maze_ing.py"]
        O1["CLI Entry Point & Menu<br/>Validates args, stderr errors,<br/>interactive menu 1-7"]
    end

    subgraph PKG["3. Reusable Package: mazegen"]
        G1["MazeGenerator.generate()<br/>WxH grid, N/E/S/W bitmasks,<br/>'42' pattern & warnings"]
        G2["MazeGenerator.solve()<br/>BFS from ENTRY to EXIT<br/>('N', 'E', 'S', 'W')"]
        G1 --> G2
    end

    subgraph EXP["4. Export & Audit"]
        E1["output_writer.py<br/>maze.txt: HEX + E/S + path"]
        E2["maze_analyzer.py<br/>Coherence & loop checks"]
    end

    subgraph VIS["5. Visualization: visualizer.py"]
        V1["maze_grid -> visual_grid<br/>(2*H+1) x (2*W+1) at odd coords"]
        V2["themes.py<br/>Retro, Galaxy, Space Invaders"]
        V3["key_input.py<br/>TTY vs input() fallback"]
    end

    subgraph PLAY["6. Playable Mode"]
        P1["WASD Movement<br/>Validates step, uses prev_cell<br/>& restores previous cell"]
        P2["Victory State<br/>Animation on reaching EXIT"]
        P1 --> P2
    end

    C2 -->|"MazeConfig"| O1
    O1 -->|"config"| G1
    G1 -->|"grid, blocked_42, warning"| O1
    G2 -->|"solution_str"| O1
    O1 -->|"grid + path"| E1
    O1 -->|"grid, path, theme"| V1
    V2 -.-> V1
    V3 -.-> P1
    V1 -->|"playable"| P1
```

## Team and Project Management

- **Team roles:** `jmunoz-j` and `apaniagu` collaborated on the implementation, configuration/parsing, visual rendering, packaging, and testing of A-Maze-Ing.

- ***jmunoz-j***: Configuration parser and error management, CLI orchestrator (`a_maze_ing.py`), and hex maze file export (`output_writer.py`).

- ***apaniagu***: Maze generation algorithm, shortest-path solving (`solve()`), `"42"` pattern handling, and the reusable `mazegen` package.

- **Shared responsibilities (`jmunoz-j` and `apaniagu`):** Visualization (including themes), keyboard/terminal input, `Makefile`, final testing, and `README.md`.

- **Planned schedule vs. actual progress:** Development progressed from configuration parsing, bitmask maze generation, BFS solving, and hex output export to interactive ANSI visualization, themes, playable mode, `Makefile`/`pyproject.toml` packaging, and targeted bug fixes around menu flows, `flake8`/`mypy` compliance, `MazeGenerator.warning` lifecycle, and `stderr` output.

- **Tools used:** Python 3 (`venv`), `make`, `pip`, `setuptools` (`build`), `flake8`, `mypy`, `pdb`, `termios`/`tty`, and Git.

## Resources

- Python documentation on `dataclasses`, `collections.deque`, `random`, `sys`, and terminal control (`termios`, `tty`, ANSI escape sequences).

- Python packaging documentation (`pyproject.toml`, `setuptools`, PEP 621 / PEP 639) and graph traversal references (Depth-First Search / recursive backtracker and Breadth-First Search).

- **AI usage:** AI tools were used during development for debugging `flake8` formatting issues, resolving `pyproject.toml` license configuration errors, refining `MazeGenerator` warning handling and `stderr` stream usage, reviewing edge cases, and structuring documentation. All code, tests, and final changes were reviewed and verified by the team.