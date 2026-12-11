from config_parser import config_parser
from mazegen import MazeGenerator
from output_writer import write_output
from visualizer import maze_visualizer
import random
from themes import print_theme
import sys
from key_input import get_key


def exit_with_error(error: Exception) -> None:
    print("\n=== A-Maze-ing ===\n"
          "Ops! An error occurred:\n"
          f"└ {error}\n\n"
          "Please, solve it and run again.\n"
          "Press any key to finish."
          )
    get_key()
    print("\033[?1049l\033[?25h", end="")
    sys.exit(1)


if __name__ == "__main__":
    # 1049h hide history of console, 25l hide the text bar
    print("\033[?1049h\033[?25l", end="")
    # Setting variables
    wall_color = "33"
    show_solution = False
    regenerate = False
    playable = False
    selection = "0"
    theme_selection = "0"

    # Generating maze variables:
    try:
        if len(sys.argv) < 2:
            raise Exception("Too few arguments: "
                            "Usage 'python3 a_maze_ing.py config.txt'")
        if len(sys.argv) > 2:
            raise Exception("Too many arguments: "
                            "Usage 'python3 a_maze_ing.py config.txt'")
        config = config_parser(sys.argv[1])
        default_perfect = config.perfect
        generator = MazeGenerator(config)
        maze_grid = generator.generate()
        solution_str = generator.solve()
        block_42 = generator.blocked_42
        write_output(maze_grid, config, solution_str)
    except Exception as error:
        exit_with_error(error)

    prompt_menu = (
        "\n=== A-Maze-ing ===\n"
        "1. Re-generate a new maze\n"
        "2. Show / hide the shortest path\n"
        "3. Switch mode (One Single Path / Playable board(Pac-Man)\n"
        "4. Rotate the wall colours\n"
        "5. Change theme\n"
        "6. Let's Play! :)\n"
        "7. Quit\n"
        "Select an option: "
    )

    # Selection menu
    while selection != "7":
        # 033[2J clean all console, [H put the cursor to top left
        print("\033[2J\033[H", end="")

        if selection == "1" or selection == "3":
            config.seed = random.randint(0, 999999)
            generator = MazeGenerator(config)
            maze_grid = generator.generate()
            solution_str = generator.solve()
            block_42 = generator.blocked_42
            write_output(maze_grid, config, solution_str)

        maze_visualizer(maze_grid, config, solution_str,
                        show_solution, wall_color, playable,
                        block_42, theme_selection)

        if playable:
            playable = False
            print("\033[2J\033[H", end="")
            maze_visualizer(maze_grid, config, solution_str,
                            show_solution, wall_color, playable,
                            block_42, theme_selection)
            selection = "0"

        if selection != "6":
            print(prompt_menu, end="", flush=True)

        # show hide cursor on input
        print("\033[?25h", end="")
        selection = input()
        print("\033[?25l", end="")

        if selection == "2":
            show_solution = not show_solution

        if selection == "3":
            config.perfect = not config.perfect

        if selection == "4":
            prev = wall_color
            while prev == wall_color:
                wall_color = str(random.randint(31, 36))
        if selection == "5":
            print("\033[2J\033[H", end="")
            maze_visualizer(maze_grid, config, solution_str,
                            show_solution, wall_color, playable,
                            block_42, theme_selection)
            print_theme()
            print("\033[?25h", end="")
            theme_selection = input("Select a theme: ")
            print("\033[?25l", end="")
        if selection == "6":
            playable = True
    print("\033[?1049l\033[?25h", end="")
