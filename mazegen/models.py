from dataclasses import dataclass


@dataclass
class MazeConfig:
    width: int = 0
    height: int = 0
    entry: tuple[int, int] = (0, 0)
    exit: tuple[int, int] = (0, 0)
    output_file: str = ""
    perfect: bool = False
    seed: int | None = None
