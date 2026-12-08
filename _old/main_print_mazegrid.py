from mazegen import MazeConfig, MazeGenerator
from visualizer import maze_visualizer


def main() -> None:
    config = MazeConfig(
        width=20,
        height=10,
        entry=(0, 0),
        exit=(6, 4),
        output_file="maze.txt",
        perfect=True,
        seed=42,
    )

    generator = MazeGenerator(config)
    maze_grid = generator.generate()
    solution_str = generator.solve()

    maze_visualizer(maze_grid, config, solution_str)

    # Inspección rápida de las celdas reservadas para '42'
    print("Celdas en blocked_42:", sorted(generator.blocked_42))


if __name__ == "__main__":
    main()