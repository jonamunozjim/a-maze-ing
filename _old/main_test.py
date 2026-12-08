from config_parser import config_parser
from mazegen import MazeGenerator
from output_writer import write_output
from visualizer import maze_visualizer


def main() -> None:
    # 1. Leer y validar la configuración desde config.txt
    config = config_parser("config.txt")

    # 2. Generar el laberinto y calcular la ruta de solución
    generator = MazeGenerator(config)
    maze_grid = generator.generate()
    solution_str = generator.solve()

    # 3. Escribir el archivo de salida (por ejemplo, maze.txt)
    write_output(maze_grid, config, solution_str)

    # 4. Mostrar la representación visual en consola
    maze_visualizer(maze_grid, config, solution_str)


if __name__ == "__main__":
    main()