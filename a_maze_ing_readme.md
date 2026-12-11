*This project has been created as part of the 42 curriculum by apaniagu, jmunoz-j*

# A-Maze-ing

## Description

**A-Maze-ing** is a maze generator, solver, and visualizer written in Python (`3.10+`). It reads maze parameters from a configuration file, generates either a perfect maze (single unique path between entrance and exit) or a playable board with loops, exports the grid in hexadecimal wall encoding along with the shortest solution path, and displays the result interactively.

The generation and solving logic is isolated inside a reusable package (`mazegen`) so it can be built, distributed, and imported by other projects, while terminal input and display utilities handle interactive play and cross-platform keyboard control safely even in non-TTY environments.

## Instructions

### 1. Environment & Dependencies

Create a virtual environment and install the package in editable mode along with the development and packaging tools using `make`:

```bash
make venv
source venv/bin/activate
make install
```

### 2. Running the Program

Execute the main script with a configuration file (a default configuration file is provided in the repository):

```bash
make run
# or directly:
python3 a_maze_ing.py config.txt
```

### 3. Debugging, Linting, and Cleaning

```bash
make debug        # Run under pdb
make lint         # Run flake8 and mypy checks
make lint-strict  # Run flake8 and mypy --strict
make clean        # Remove cache and build artifacts
```

### 4. Building the `mazegen` Package

Build the distributable package (`mazegen-*.whl` / `mazegen-*.tar.gz`) from the repository sources:

```bash
make build
```

## Configuration File Format

The configuration file uses one `KEY=VALUE` pair per line. Empty lines and lines starting with `#` are ignored.

Mandatory keys:

| Key | Description | Example |
| :--- | :--- | :--- |
| `WIDTH` | Maze width in number of cells | `WIDTH=20` |
| `HEIGHT` | Maze height in number of cells | `HEIGHT=15` |
| `ENTRY` | Entry coordinates `(x,y)` | `ENTRY=0,0` |
| `EXIT` | Exit coordinates `(x,y)` | `EXIT=19,14` |
| `OUTPUT_FILE` | Output file path for the encoded maze | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | Whether the maze has a single unique path (`True`/`False`) | `PERFECT=True` |

Optional keys (if supported by your configuration parser):

- `SEED` (or `seed`): Integer seed for reproducible random generation.

## Maze Generation Algorithm

- **Chosen algorithm:** `<Describe your chosen algorithm, e.g., Recursive Backtracker / Prim's / Kruskal's + loop carving for non-perfect boards>`
- **Why we chose it:** `<Explain why this algorithm fits your requirements, such as controlling dead-ends, creating loops when PERFECT=False, reserving the "42" pattern cells, and supporting deterministic seeds>`

## Code Reusability (`mazegen`)

The standalone `mazegen` package exposes the maze generator class so it can be reused in future projects and installed via `pip`:

```bash
pip install mazegen-1.0.0-py3-none-any.whl
```

### Instantiation and Basic Example

```python
from mazegen import MazeGenerator

generator = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),
    exit=(19, 14),
    perfect=True,
    seed=42,
)
generator.generate()

maze_data = generator.get_maze()
solution_path = generator.get_path()
```

### Custom Parameters

- `width` and `height`: Dimensions of the maze grid in cells.
- `entry` and `exit`: Start and exit `(x, y)` coordinates within the grid bounds.
- `perfect`: `True` for a single unique path between entry and exit; `False` for a connected board with loops.
- `seed`: Optional seed to reproduce the exact same maze layout.

### Accessing Maze Structure and Solution

- **Maze structure:** Access the generated grid/cells through the generator instance (note that the internal representation in `mazegen` does not have to match the hexadecimal output file format).
- **Solution:** Retrieve a valid path (or shortest path) from entry to exit from the generator instance.

See `LICENSE.md` at the root of the repository for reuse and distribution terms.

## Team and Project Management

- **Team roles:** `<List each team member, their 42 login, and their responsibilities>`
- **Planned schedule vs. actual progress:** `<Summarize how initial planning evolved through implementation, testing, packaging, and debugging>`
- **What worked well and what could be improved:** `<Reflect on workflow, architecture, edge cases, and areas to improve>`
- **Tools used:** `<List editor, git, make, flake8, mypy, build, pytest/unittest, etc.>`

## Recent Technical Notes

- **Cross-platform keyboard input (`key_input.py`):** Handles both interactive TTY sessions and non-TTY/redirected input safely. `silence_keyboard()` returns `list[Any] | None` when terminal attributes are captured on a TTY and `None` otherwise, while `restore_silence_keyboard(old: list[Any] | None)` safely skips restoration when `old` is absent or `stdin` is not a TTY. Platform-specific `msvcrt` calls (`getwch`, `kbhit`) are guarded for Windows (`os.name == "nt"`).
- **Maze validation:** Verified generated maze outputs (`maze.txt`, `maze_2.txt`, `maze_4.txt`) against both `PERFECT=True` and `PERFECT=False` configurations to confirm wall consistency and path connectivity.

## Resources

- Classic references on maze generation algorithms, graph theory (spanning trees, shortest paths), and Python packaging (`setuptools`, `PEP 621`, `PEP 639`).
- **AI usage:** `<Describe how AI tools were used, for which tasks—such as brainstorming, debugging build/lint configuration, or drafting documentation—and which parts of the project were reviewed and verified by the team>`