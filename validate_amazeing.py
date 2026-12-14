#!/usr/bin/env python3
"""Standalone validator for the 42 A-Maze-ing (v2.3) project.

Usage:
    python3 validate_amazeing.py [project_dir]

If project_dir is omitted, the current working directory is validated.
Uses only the Python standard library (Python 3.10+). If flake8/mypy are
installed in the active environment, it also runs them automatically.
"""

from __future__ import annotations

import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import deque
from pathlib import Path
from typing import Any

NORTH, EAST, SOUTH, WEST = 1, 2, 4, 8
DIRS: dict[str, tuple[int, int, int, int]] = {
    "N": (0, -1, NORTH, SOUTH),
    "E": (1, 0, EAST, WEST),
    "S": (0, 1, SOUTH, NORTH),
    "W": (-1, 0, WEST, EAST),
}


class Reporter:
    """Collects and prints PASS / WARN / FAIL / SKIP check results."""

    def __init__(self) -> None:
        self.counts: dict[str, int] = {
            "PASS": 0,
            "WARN": 0,
            "FAIL": 0,
            "SKIP": 0,
        }

    def log(self, status: str, name: str, detail: str = "") -> None:
        self.counts[status] += 1
        suffix = f" — {detail}" if detail else ""
        print(f"[{status:4}] {name}{suffix}")

    def pass_(self, name: str, detail: str = "") -> None:
        self.log("PASS", name, detail)

    def warn(self, name: str, detail: str = "") -> None:
        self.log("WARN", name, detail)

    def fail(self, name: str, detail: str = "") -> None:
        self.log("FAIL", name, detail)

    def skip(self, name: str, detail: str = "") -> None:
        self.log("SKIP", name, detail)

    def summary(self) -> int:
        print("\n" + "=" * 60)
        print(
            f"Summary: {self.counts['PASS']} PASS | "
            f"{self.counts['WARN']} WARN | "
            f"{self.counts['FAIL']} FAIL | "
            f"{self.counts['SKIP']} SKIP"
        )
        print("=" * 60)
        return 1 if self.counts["FAIL"] > 0 else 0


def check_structure(root: Path, rep: Reporter) -> None:
    print("\n=== 1. Project Structure & Required Files ===")
    required_files = [
        "a_maze_ing.py",
        "Makefile",
        "README.md",
        "LICENSE.md",
        ".gitignore",
        "config.txt",
    ]
    for rel in required_files:
        if (root / rel).is_file():
            rep.pass_(f"File exists: {rel}")
        else:
            rep.fail(f"File missing: {rel}")

    pkgs = glob.glob(str(root / "mazegen-*.whl")) + glob.glob(
        str(root / "mazegen-*.tar.gz")
    )
    if pkgs:
        names = ", ".join(Path(p).name for p in pkgs)
        rep.pass_("Root mazegen-* package found", names)
    else:
        rep.fail(
            "Root mazegen-* package missing",
            "Expected mazegen-*.whl or mazegen-*.tar.gz at repo root",
        )

    makefile = root / "Makefile"
    if makefile.is_file():
        mk = makefile.read_text(encoding="utf-8", errors="replace")
        for target in ("install", "run", "debug", "clean", "lint"):
            if re.search(rf"^{target}\s*:", mk, re.MULTILINE):
                rep.pass_(f"Makefile target: {target}")
            else:
                rep.fail(f"Makefile missing target: {target}")

    gitignore = root / ".gitignore"
    if gitignore.is_file():
        gi = gitignore.read_text(encoding="utf-8", errors="replace")
        recommended = [".mypy_cache", "__pycache__", "dist", "build"]
        missing = [item for item in recommended if item not in gi]
        if missing:
            rep.warn(".gitignore patterns", f"Consider adding: {', '.join(missing)}")
        else:
            rep.pass_(".gitignore covers common Python artifacts")

    readme = root / "README.md"
    if readme.is_file():
        text = readme.read_text(encoding="utf-8", errors="replace")
        first_line = text.splitlines()[0].strip() if text.splitlines() else ""
        if re.match(
            r"^(\*|_).+created as part of the 42 curriculum by .+(\*|_)$",
            first_line,
            re.IGNORECASE,
        ):
            rep.pass_("README.md first line format")
        else:
            rep.fail(
                "README.md first line format",
                f"Got: {first_line!r}",
            )

        required_sections = [
            "Description",
            "Instructions",
            "Resources",
        ]
        for sec in required_sections:
            if re.search(rf"^#+\s+{sec}\b", text, re.MULTILINE | re.IGNORECASE):
                rep.pass_(f"README.md section: {sec}")
            else:
                rep.fail(f"README.md missing section: {sec}")

        placeholders = re.findall(r"`<[^>]+>`", text)
        if placeholders:
            rep.fail(
                "README.md has unfilled placeholders",
                f"{len(placeholders)} found (e.g. {placeholders[0]})",
            )
        else:
            rep.pass_("README.md has no template placeholders")

    pkg_readme = root / "mazegen" / "README.md"
    if pkg_readme.is_file():
        ptext = pkg_readme.read_text(encoding="utf-8", errors="replace")
        fence_count = ptext.count("```")
        if fence_count % 2 != 0:
            rep.fail(
                "mazegen/README.md formatting",
                f"Unclosed code fence ({fence_count} backtick fences)",
            )
        elif len(ptext.strip()) < 100:
            rep.warn(
                "mazegen/README.md completeness",
                f"Very short ({len(ptext.strip())} chars)",
            )
        else:
            rep.pass_("mazegen/README.md looks well-formed")
    else:
        rep.warn("mazegen/README.md missing")


def check_style_and_linters(root: Path, rep: Reporter) -> None:
    print("\n=== 2. Style & Static Analysis ===")
    ignore_dirs = {"__pycache__", ".mypy_cache", ".pytest_cache", "venv", ".venv", "dist", "build"}
    py_files = [
        p
        for p in root.rglob("*.py")
        if not any(part in ignore_dirs for part in p.parts)
        and p.name not in {"maze_analyzer.py", Path(__file__).name}
    ]
    style_issues: list[str] = []
    for p in sorted(py_files):
        text = p.read_text(encoding="utf-8", errors="replace")
        lines = text.splitlines()
        rel = p.relative_to(root)
        for i, line in enumerate(lines, 1):
            if len(line) > 79:
                style_issues.append(f"{rel}:{i} line too long ({len(line)} > 79)")
            if line != line.rstrip(" \t"):
                style_issues.append(f"{rel}:{i} trailing whitespace")
            if "\t" in line:
                style_issues.append(f"{rel}:{i} tab indentation")
        if text and not text.endswith("\n"):
            style_issues.append(f"{rel}:{len(lines)} missing EOF newline")

    if style_issues:
        rep.fail(
            "Basic PEP 8 check",
            f"{len(style_issues)} issue(s), first: {style_issues[0]}",
        )
    else:
        rep.pass_("Basic PEP 8 check", f"{len(py_files)} files clean")

    for tool, args in [
        ("flake8", [".", "--exclude", "venv,.venv"]),
        (
            "mypy",
            [
                ".",
                "--warn-return-any",
                "--warn-unused-ignores",
                "--ignore-missing-imports",
                "--disallow-untyped-defs",
                "--check-untyped-defs",
                "--exclude",
                "venv|.venv",
            ],
        ),
    ]:
        exe = shutil.which(tool)
        if exe is None:
            rep.skip(f"{tool} check", f"{tool} is not installed in this environment")
            continue
        res = subprocess.run(
            [exe, *args], cwd=root, capture_output=True, text=True, timeout=60
        )
        if res.returncode == 0:
            rep.pass_(f"{tool} check")
        else:
            first = (res.stdout + res.stderr).strip().splitlines()[0]
            rep.fail(f"{tool} check", first)


def check_maze_invariants(
    grid: list[list[int]],
    width: int,
    height: int,
    entry: tuple[int, int],
    exit_: tuple[int, int],
    perfect: bool,
    blocked_42: set[tuple[int, int]],
    sol: str,
) -> tuple[list[str], int, int]:
    """Return (errors, loops, real_dead_ends)."""
    errs: list[str] = []

    if len(grid) != height or any(len(row) != width for row in grid):
        return [f"Grid shape mismatch (expected {height}x{width})"], 0, 0

    # External borders
    for x in range(width):
        if not (grid[0][x] & NORTH):
            errs.append(f"Open north border at ({x}, 0)")
        if not (grid[height - 1][x] & SOUTH):
            errs.append(f"Open south border at ({x}, {height - 1})")
    for y in range(height):
        if not (grid[y][0] & WEST):
            errs.append(f"Open west border at (0, {y})")
        if not (grid[y][width - 1] & EAST):
            errs.append(f"Open east border at ({width - 1}, {y})")

    # Shared wall coherence
    for y in range(height):
        for x in range(width):
            cell = grid[y][x]
            if x + 1 < width and bool(cell & EAST) != bool(grid[y][x + 1] & WEST):
                errs.append(f"E/W mismatch between ({x},{y}) and ({x + 1},{y})")
            if y + 1 < height and bool(cell & SOUTH) != bool(grid[y + 1][x] & NORTH):
                errs.append(f"S/N mismatch between ({x},{y}) and ({x},{y + 1})")

    # No open 3x3 areas
    for ty in range(height - 2):
        for tx in range(width - 2):
            open_3x3 = True
            for dy in range(3):
                for dx in range(3):
                    cell = grid[ty + dy][tx + dx]
                    if dx < 2 and (cell & EAST):
                        open_3x3 = False
                    if dy < 2 and (cell & SOUTH):
                        open_3x3 = False
            if open_3x3:
                errs.append(f"Open 3x3 area at ({tx},{ty})")

    # '42' cells fully closed
    for x42, y42 in blocked_42:
        if grid[y42][x42] != 15:
            errs.append(f"'42' cell ({x42},{y42}) != 15 (got {grid[y42][x42]})")

    # BFS reachability and shortest path
    queue: deque[tuple[int, int, int]] = deque([(entry[0], entry[1], 0)])
    dist: dict[tuple[int, int], int] = {entry: 0}
    while queue:
        x, y, d = queue.popleft()
        cell = grid[y][x]
        for _, (dx, dy, wb, _) in DIRS.items():
            if not (cell & wb):
                nx, ny = x + dx, y + dy
                if 0 <= nx < width and 0 <= ny < height and (nx, ny) not in dist:
                    dist[(nx, ny)] = d + 1
                    queue.append((nx, ny, d + 1))

    expected_cells = width * height - len(blocked_42)
    if len(dist) != expected_cells:
        errs.append(
            f"Reachable {len(dist)} != expected {expected_cells} (isolated cells)"
        )

    if exit_ not in dist:
        errs.append("Exit is not reachable from entry")
    else:
        # Walk solution path explicitly
        px, py = entry
        for idx, ch in enumerate(sol):
            if ch not in DIRS:
                errs.append(f"Invalid path char {ch!r} at index {idx}")
                break
            dx, dy, wb, _ = DIRS[ch]
            if grid[py][px] & wb:
                errs.append(f"Path crosses wall {ch} at ({px},{py})")
                break
            px += dx
            py += dy
            if not (0 <= px < width and 0 <= py < height):
                errs.append(f"Path exits bounds at ({px},{py})")
                break
        if (px, py) != exit_:
            errs.append(f"Path ends at {(px, py)}, expected {exit_}")
        elif len(sol) != dist[exit_]:
            errs.append(
                f"Path length {len(sol)} != shortest BFS length {dist[exit_]}"
            )

    # Loops & dead-ends
    edges = 0
    dead_ends = 0
    for y in range(height):
        for x in range(width):
            if (x, y) in blocked_42:
                continue
            cell = grid[y][x]
            if x + 1 < width and not (cell & EAST):
                edges += 1
            if y + 1 < height and not (cell & SOUTH):
                edges += 1
            if bin(cell).count("1") == 3:
                dead_ends += 1

    loops = edges - len(dist) + 1
    if perfect and loops != 0:
        errs.append(f"PERFECT=True has {loops} loop(s), expected 0")
    if not perfect:
        key_points = [
            (0, 0),
            (width - 1, 0),
            (0, height - 1),
            (width - 1, height - 1),
            (width // 2, height // 2),
        ]
        for pt in key_points:
            if pt not in dist:
                errs.append(f"Key Pac-Man cell {pt} not reachable")
        if width * height >= 9 and loops < 2:
            errs.append(f"PERFECT=False has only {loops} loop(s), need >= 2")

    return errs, loops, dead_ends


def check_output_format(path: Path, width: int, height: int, entry: tuple[int, int], exit_: tuple[int, int]) -> list[str]:
    errs: list[str] = []
    raw = path.read_bytes()
    text = raw.decode("utf-8", errors="replace")
    if not text.endswith("\n"):
        errs.append("Missing trailing '\\n' on last line (Subject IV.5)")
    lines = text.splitlines()
    if len(lines) != height + 4:
        errs.append(f"Expected {height + 4} lines, got {len(lines)}")
        return errs
    for y in range(height):
        if len(lines[y]) != width:
            errs.append(f"Row {y} length {len(lines[y])} != {width}")
        elif not all(c in "0123456789ABCDEFabcdef" for c in lines[y]):
            errs.append(f"Row {y} contains non-hex characters")
    if lines[height] != "":
        errs.append(f"Separator line {height} is not empty: {lines[height]!r}")
    if lines[height + 1] != f"{entry[0]},{entry[1]}":
        errs.append(f"Entry line mismatch: {lines[height + 1]!r}")
    if lines[height + 2] != f"{exit_[0]},{exit_[1]}":
        errs.append(f"Exit line mismatch: {lines[height + 2]!r}")
    if not all(c in "NESW" for c in lines[height + 3]):
        errs.append("Solution line contains chars outside NESW")
    return errs


def check_mazegen_and_output(root: Path, rep: Reporter) -> None:
    print("\n=== 3. Maze Generation, Solving & Output Format ===")
    sys.path.insert(0, str(root))
    try:
        from mazegen import MazeConfig, MazeGenerator  # type: ignore
    except Exception as exc:
        rep.fail("Import mazegen", f"{type(exc).__name__}: {exc}")
        return
    rep.pass_("Import mazegen (MazeConfig, MazeGenerator)")

    # Reproducibility
    c1 = MazeConfig(width=20, height=15, entry=(0, 0), exit=(19, 14), perfect=True, seed=123)
    c2 = MazeConfig(width=20, height=15, entry=(0, 0), exit=(19, 14), perfect=False, seed=123)
    same_perf = MazeGenerator(c1).generate() == MazeGenerator(c1).generate()
    same_pac = MazeGenerator(c2).generate() == MazeGenerator(c2).generate()
    if same_perf and same_pac:
        rep.pass_("Seed reproducibility (perfect & non-perfect)")
    else:
        rep.fail("Seed reproducibility", f"perfect={same_perf}, non-perfect={same_pac}")

    # Matrix of test cases
    cases: list[tuple[int, int, tuple[int, int], tuple[int, int], bool]] = [
        (1, 2, (0, 0), (0, 1), True),
        (2, 1, (0, 0), (1, 0), True),
        (5, 5, (0, 0), (4, 4), False),
        (8, 6, (0, 0), (7, 5), False),
        (9, 7, (0, 0), (8, 6), False),
        (9, 7, (0, 0), (8, 6), True),
        (15, 15, (0, 0), (14, 14), False),
        (20, 15, (0, 0), (19, 14), True),
        (20, 15, (0, 0), (19, 14), False),
        (30, 20, (0, 0), (29, 19), False),
        (50, 50, (0, 0), (49, 49), False),
        (15, 15, (4, 5), (0, 0), False),  # overlaps '42'
    ]
    failures: list[str] = []
    max_dead_ends = 0
    for w, h, en, ex, perf in cases:
        for seed in (0, 42, 99):
            cfg = MazeConfig(width=w, height=h, entry=en, exit=ex, perfect=perf, seed=seed)
            gen = MazeGenerator(cfg)
            try:
                grid = gen.generate()
                sol = gen.solve()
            except Exception as exc:
                failures.append(f"{w}x{h} perf={perf} seed={seed}: {type(exc).__name__}: {exc}")
                continue
            blocked = getattr(gen, "blocked_42", set())
            errs, _, dead_ends = check_maze_invariants(grid, w, h, en, ex, perf, blocked, sol)
            if errs:
                failures.append(f"{w}x{h} perf={perf} seed={seed}: {errs[0]}")
            if not perf and w >= 9 and h >= 7:
                max_dead_ends = max(max_dead_ends, dead_ends)

    if failures:
        rep.fail(f"Maze invariants ({len(cases) * 3} runs)", f"{len(failures)} failed; first: {failures[0]}")
    else:
        rep.pass_(f"Maze invariants ({len(cases) * 3} runs)")

    if max_dead_ends == 0:
        rep.pass_("Non-perfect dead-ends (9x7..50x50)", "0 dead-ends (bonus-grade)")
    elif max_dead_ends <= 2:
        rep.warn("Non-perfect dead-ends", f"Max {max_dead_ends} dead-ends (tolerated)")
    else:
        rep.warn("Non-perfect dead-ends", f"Max {max_dead_ends} dead-ends (aim for <= 2)")

    # Large maze check (100x100)
    try:
        big_cfg = MazeConfig(width=100, height=100, entry=(0, 0), exit=(99, 99), perfect=True, seed=42)
        big_gen = MazeGenerator(big_cfg)
        big_gen.generate()
        big_sol = big_gen.solve()
        rep.pass_("Large maze (100x100)", f"solution len={len(big_sol)}")
    except Exception as exc:
        rep.fail("Large maze (100x100)", f"{type(exc).__name__}: {exc}")

    # Output writer format check
    try:
        from output_writer import write_output  # type: ignore

        with tempfile.NamedTemporaryFile(delete=False, suffix=".txt") as tf:
            out_path = Path(tf.name)
        cfg = MazeConfig(
            width=15, height=15, entry=(0, 0), exit=(14, 14),
            output_file=str(out_path), perfect=False, seed=42,
        )
        gen = MazeGenerator(cfg)
        grid = gen.generate()
        sol = gen.solve()
        write_output(grid, cfg, sol)
        fmt_errs = check_output_format(out_path, 15, 15, (0, 0), (14, 14))
        if fmt_errs:
            rep.fail("Output file format (write_output)", "; ".join(fmt_errs))
        else:
            rep.pass_("Output file format (write_output)")

        analyzer = root / "maze_analyzer.py"
        if analyzer.is_file():
            res = subprocess.run(
                [sys.executable, str(analyzer), str(out_path), "--max-dead-ends", "0"],
                capture_output=True, text=True, timeout=15,
            )
            if res.returncode == 0:
                rep.pass_("maze_analyzer.py (--max-dead-ends 0)")
            else:
                rep.warn("maze_analyzer.py (--max-dead-ends 0)", res.stdout.strip().splitlines()[-1])
        else:
            rep.skip("maze_analyzer.py", "Not present in project directory")
        out_path.unlink(missing_ok=True)
    except Exception as exc:
        rep.fail("Output writer check", f"{type(exc).__name__}: {exc}")


def check_config_and_cli(root: Path, rep: Reporter) -> None:
    print("\n=== 4. Config Parser & CLI Error Handling ===")
    try:
        from config_parser import config_parser  # type: ignore

        bad_cases: dict[str, str] = {
            "missing_key": "WIDTH=10\nHEIGHT=10\n",
            "duplicate_key": "WIDTH=10\nWIDTH=12\nHEIGHT=10\nENTRY=0,0\nEXIT=9,9\nOUTPUT_FILE=o.txt\nPERFECT=True\n",
            "zero_width": "WIDTH=0\nHEIGHT=10\nENTRY=0,0\nEXIT=0,9\nOUTPUT_FILE=o.txt\nPERFECT=True\n",
            "same_entry_exit": "WIDTH=10\nHEIGHT=10\nENTRY=1,1\nEXIT=1,1\nOUTPUT_FILE=o.txt\nPERFECT=True\n",
            "oob_entry": "WIDTH=10\nHEIGHT=10\nENTRY=10,0\nEXIT=0,0\nOUTPUT_FILE=o.txt\nPERFECT=True\n",
            "bad_perfect": "WIDTH=10\nHEIGHT=10\nENTRY=0,0\nEXIT=9,9\nOUTPUT_FILE=o.txt\nPERFECT=Yes\n",
            "unknown_key": "WIDTH=10\nHEIGHT=10\nENTRY=0,0\nEXIT=9,9\nOUTPUT_FILE=o.txt\nPERFECT=True\nFOO=bar\n",
            "bad_seed": "WIDTH=10\nHEIGHT=10\nENTRY=0,0\nEXIT=9,9\nOUTPUT_FILE=o.txt\nPERFECT=True\nSEED=abc\n",
        }
        accepted: list[str] = []
        for name, content in bad_cases.items():
            with tempfile.NamedTemporaryFile("w", delete=False, suffix=".txt") as tf:
                tf.write(content)
                p = Path(tf.name)
            try:
                config_parser(str(p))
                accepted.append(name)
            except Exception:
                pass
            finally:
                p.unlink(missing_ok=True)
        if accepted:
            rep.fail("config_parser rejects invalid configs", f"Accepted: {', '.join(accepted)}")
        else:
            rep.pass_(f"config_parser rejects invalid configs ({len(bad_cases)} cases)")
    except Exception as exc:
        rep.fail("Import config_parser", f"{type(exc).__name__}: {exc}")

    # Non-interactive CLI error exit (detects hangs waiting for keypress)
    main_script = root / "a_maze_ing.py"
    if not main_script.is_file():
        return
    try:
        res = subprocess.run(
            [sys.executable, str(main_script), "definitely_missing_config.txt"],
            cwd=root,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=5,
        )
        combined = (res.stdout + res.stderr).lower()
        if res.returncode == 0:
            rep.fail("CLI missing config exit code", "Returned 0 instead of non-zero")
        elif "eoferror" in combined or "traceback" in combined:
            rep.fail(
                "CLI missing config handling",
                "Crashed with traceback/EOFError on non-interactive stdin",
            )
        else:
            rep.pass_("CLI missing config exits cleanly")
    except subprocess.TimeoutExpired:
        rep.fail("CLI missing config handling", "Timed out (waits for keypress on error)")


def main() -> int:
    target = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
    print(f"Validating A-Maze-ing project at: {target}")
    if not target.is_dir():
        print(f"Error: directory does not exist: {target}", file=sys.stderr)
        return 2

    rep = Reporter()
    check_structure(target, rep)
    check_style_and_linters(target, rep)
    check_mazegen_and_output(target, rep)
    check_config_and_cli(target, rep)
    return rep.summary()


if __name__ == "__main__":
    raise SystemExit(main())
