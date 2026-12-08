from config_parser import config_parser
from mazegen import MazeGenerator
from output_writer import write_output
from visualizer import maze_visualizer
import random

if __name__ == "__main__":
    # Setting variables
    wall_color = 33
    show_solution = False
    regenerate = False
    playable = False
    selection = "0"

    # Generating maze variables:
    config = config_parser("config.txt")
    generator = MazeGenerator(config)
    maze_grid = generator.generate()
    solution_str = generator.solve()
    write_output(maze_grid, config, solution_str)
    maze_visualizer(maze_grid, config, solution_str,
                    show_solution, wall_color, playable)

    # Selection menu
    while "5" not in selection:
        print("\033[2J\033[H")

        if "1" in selection:
            generator = MazeGenerator(config)
            maze_grid = generator.generate()
            solution_str = generator.solve()
            write_output(maze_grid, config, solution_str)

        maze_visualizer(maze_grid, config, solution_str,
                        show_solution, wall_color, playable)
        playable = False
        print("=== A-Maze-ing ===\n"
              "1. Re-generate a new maze\n"
              "2. Show / hide the shortest path\n"
              "3. Rotate the wall colours\n"
              "4. Let's Play! :)\n"
              "5. Quit\n"
              )
        selection = input("Select an option: ")
        if "2" in selection:
            show_solution = not show_solution
        if "3" in selection:
            wall_color = str(random.randint(31, 35))
        if "4" in selection:
            playable = True