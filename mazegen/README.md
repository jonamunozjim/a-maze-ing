# mazegen

Reusable maze generation and solving module.

## Installation

Install the built package (`.whl` or `.tar.gz`) or install in editable mode from the repository:

```bash
# Install from the built wheel package
pip install mazegen-1.0.0-py3-none-any.whl

# Or install from the source distribution
pip install mazegen-1.0.0.tar.gz

# Or install in editable mode for local development
pip install -e .
```

## Quick Usage

Import the generator and solver components in your Python project:

```python
from mazegen import MazeGenerator, MazeSolver

# Example initialization (adjust parameters to match your API)
generator = MazeGenerator(width=20, height=20)
maze = generator.generate()

solver = MazeSolver(maze)
solution = solver.solve()
```

## Building from Source

To build the distribution files (`.whl` and `.tar.gz`) locally using Python's standard `build` module:

```bash
pip install build
python3 -m build
```

The generated artifacts will be placed in the `dist/` directory.