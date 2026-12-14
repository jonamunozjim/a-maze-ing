"""Core maze generation and solving module for A-Maze-ing."""


import random
from collections import deque
from .models import MazeConfig

# Bitmask for each cardinal directions
NORTH: int = 1  # 0001
EAST: int = 2  # 0010
SOUTH: int = 4  # 0100
WEST: int = 8  # 1000
ALL_WALLS: int = 15  # 1111

# Movement dictionary: (dx, dy, current_wall_bit, opposite_wall_bit)
DIRECTIONS: dict[str, tuple[int, int, int, int]] = {
    "N": (0, -1, NORTH, SOUTH),
    "E": (1, 0, EAST, WEST),
    "S": (0, 1, SOUTH, NORTH),
    "W": (-1, 0, WEST, EAST),
}


class MazeGenerator:
    """Maze generator with the config of .txt and
    supporting both perfect mode and Pac-Man mode."""
    def __init__(self, config: MazeConfig) -> None:
        """Initialize the generator with the provided configuration.
        config: Dataclass object with dimensions, entry, exit, mode, and seed.
        return: None
        """
        self.width: int = config.width
        self.height: int = config.height
        self.entry: tuple[int, int] = config.entry
        self.exit: tuple[int, int] = config.exit
        self.perfect: bool = config.perfect
        self.seed: int | None = config.seed
        self.warning: list[str] = []

        # Initialize matrix with all walls closed (15 or 1111 in bits)
        self.grid: list[list[int]] = [
            [ALL_WALLS for _ in range(self.width)]
            for _ in range(self.height)
        ]
        self.visited: set[tuple[int, int]] = set()
        self.blocked_42: set[tuple[int, int]] = set()

    def generate(self) -> list[list[int]]:
        """Execute the complete maze generation pipeline.
        Return: 2D list of intergers representng cell wall bitmarks.
        """
        self.warning = []
        if self.seed is not None:
            random.seed(self.seed)
        # 1. Reserve the '42' pattern in the center if it fits
        self._apply_42()
        # 2. Generate the perfect maze (single path)
        self._generate_perfect_maze()
        # 3. If not perfect, open extra loops
        if not self.perfect:
            self._apply_pacman_mode()

        return self.grid

    def _carve_passage(self, x: int, y: int,
                       direction: str) -> tuple[int, int]:
        """Remove the wall between (x, y) and its neighbour opposite wall
        x: X coordinate of the current cell
        y: Y coordinate of the current cell
        direction: Direction movement character('N','S',...)
        Return: Tuple (x, y) with the neighbour coordenates
        """
        dx, dy, wall_bit, opp_bit = DIRECTIONS[direction]
        nx, ny = x + dx, y + dy
        # (~) Invert all bits and (&=) compare de original with invert
        self.grid[y][x] &= ~wall_bit  # remove wall of the current cell
        self.grid[ny][nx] &= ~opp_bit  # remove wall of the opposite cell
        return nx, ny

    def _apply_42(self) -> None:
        """Reserve a centered '42' using (dx, dy)"""
        if self.width < 9 or self.height < 7:
            self.warning.append("Warning: Maze too small "
                                "for '42' pattern. Skipping")
            # print("Warning: Maze too small for '42' pattern. Skipping")
            return

        center_x = self.width // 2
        center_y = self.height // 2
        offsets_42: list[tuple[int, int]] = [
            # '4'
            (-3, -2),
            (-3, -1),
            (-3, 0), (-2, 0), (-1, 0),
            (-1, 1),
            (-1, 2),
            # '2'
            (1, -2), (2, -2), (3, -2),
            (3, -1),
            (1, 0), (2, 0), (3, 0),
            (1, 1),
            (1, 2), (2, 2), (3, 2),
        ]

        cells_42: set[tuple[int, int]] = set()
        for dx, dy in offsets_42:
            nx, ny = center_x + dx, center_y + dy
            if (nx, ny) == self.entry or (nx, ny) == self.exit:
                self.warning.append("Warning: '42' overlaps entry "
                                    "or exit. Skipping")
                # print("Warning: '42' overlaps entry or exit. Skipping")
                return
            cells_42.add((nx, ny))

        self.blocked_42 = cells_42
        self.visited.update(cells_42)

    def _generate_perfect_maze(self) -> None:
        """Generate a perfect maze with a tree backtracking method"""
        stack: list[tuple[int, int]] = [self.entry]
        self.visited.add(self.entry)

        while stack:
            x, y = stack[-1]  # actual cell
            neighbors: list[str] = []

            # search valid neighbors to move in them
            for direction, (dx, dy, _, _) in DIRECTIONS.items():
                nx, ny = x + dx, y + dy
                if (
                    0 <= nx < self.width  # no suprass the limits of grid
                    and 0 <= ny < self.height
                    and (nx, ny) not in self.visited
                ):
                    neighbors.append(direction)

            if neighbors:
                direction = random.choice(neighbors)
                nx, ny = self._carve_passage(x, y, direction)
                self.visited.add((nx, ny))
                stack.append((nx, ny))
            else:
                stack.pop()

    def _is_3x3_is_open(self, top_x: int, top_y: int) -> bool:
        """Check if a 3x3 block starting x, y has no internal walls.
        Args:
            top_x: top left x coordiante of 3x3 subgrid.
            top_y: top left y coordiante of 3x3 subgrid.
        Returns:
            true if all cells inside the 3x3 are connected with no walls,
            false otherwise.
        """
        # False if he 3x3 is outside de grid
        if top_x < 0 or top_y < 0:
            return False
        if top_x + 2 >= self.width or top_y + 2 >= self.height:
            return False
        # check every cell of 3x3
        for dy in range(3):
            for dx in range(3):
                cx, cy = top_x + dx, top_y + dy  # real coordinates in grid
                if (cx, cy) in self.blocked_42:
                    return False
                cell: int = self.grid[cy][cx]
                if dx < 2 and (cell & EAST):
                    return False
                if dy < 2 and (cell & SOUTH):
                    return False
        return True

    def _check_3x3(self, x: int, y: int) -> bool:
        """Check if any 3x3 subgrid near (x, y) has no internal walls."""
        # max-> the top can be max y-2, if y-2 < 0 then its 0 not negative n
        # top can be max the 0,0 and the otherside can be max height, width
        # range dont include the final number so you need to sum + 1
        for top_y in range(max(0, y - 2), min(self.height - 2, y + 1)):
            for top_x in range(max(0, x - 2), min(self.width - 2, x + 1)):
                # this loop search all posible 3x3
                # and call the function to check walls
                if self._is_3x3_is_open(top_x, top_y):
                    return True
        return False

    def _try_open_wall(self, x: int, y: int, direction: str) -> bool:
        """Open wall in direction if within bounds, not '42', and no 3x3.
        calling carve_passage method if all checks are correct"""
        dx, dy, wall_bit, opp_bit = DIRECTIONS[direction]
        nx, ny = x + dx, y + dy

        if not (0 <= nx < self.width and 0 <= ny < self.height):
            return False
        if (x, y) in self.blocked_42 or (nx, ny) in self.blocked_42:
            return False
        if not (self.grid[y][x] & wall_bit):
            return False

        self._carve_passage(x, y, direction)

        if self._check_3x3(x, y) or self._check_3x3(nx, ny):
            self.grid[y][x] |= wall_bit
            self.grid[ny][nx] |= opp_bit
            return False
        return True

    def _apply_pacman_mode(self) -> None:
        """Transform the maze into a Pac-Man style board with loops"""
        # corners and center
        key_points: list[tuple[int, int]] = [
            (0, 0),
            (self.width - 1, 0),
            (0, self.height - 1),
            (self.width - 1, self.height - 1),
            (self.width // 2, self.height // 2),
        ]
        for px, py in key_points:
            if (px, py) in self.blocked_42:
                continue
            dirs = list(DIRECTIONS.keys())
            random.shuffle(dirs)
            for d in dirs:
                if self._try_open_wall(px, py, d):
                    break
        # try open extra loops with random cells (1/6 of the total cells)
        loop_attempts: int = max(1, (self.width * self.height) // 6)
        for _ in range(loop_attempts):
            x = random.randrange(self.width)
            y = random.randrange(self.height)
            direction = random.choice(list(DIRECTIONS.keys()))
            self._try_open_wall(x, y, direction)  # try to open a valid loop
        # break the dead-ends(3 walls and 1 path)
        for y in range(self.height):
            for x in range(self.width):
                if (x, y) in self.blocked_42:
                    continue
                # transform to binary, every 1 is a wall
                if bin(self.grid[y][x]).count("1") == 3:
                    dirs = list(DIRECTIONS.keys())
                    # unsort the directions and try to break 1 wall
                    random.shuffle(dirs)
                    for d in dirs:
                        if self._try_open_wall(x, y, d):
                            break

    def solve(self) -> str:
        """Find the shortest path solution for the maze unsing BFS.
        return: String with the directions('ESEENNE...')
        """
        queue: deque[tuple[int, int, str]] = deque([
            (self.entry[0], self.entry[1], "")
        ])
        seen: set[tuple[int, int]] = {self.entry}

        while queue:
            x, y, path = queue.popleft()
            if (x, y) == self.exit:
                return path
            cell: int = self.grid[y][x]
            for direction, (dx, dy, wall_bit, _) in DIRECTIONS.items():
                if not (cell & wall_bit):
                    nx, ny = x + dx, y + dy
                    if (
                        0 <= nx < self.width
                        and 0 <= ny < self.height
                        and (nx, ny) not in seen
                    ):
                        seen.add((nx, ny))
                        queue.append((nx, ny, path + direction))
        return ""
