from config_parser import config_parser
from mazegen import MazeGenerator
from output_writer import write_output
from visualizer import maze_visualizer
import random
from themes import print_theme
import sys
from key_input import get_key


def exit_with_error(error: Exception) -> None:
    '''
    Auxiliary function for errors catching:
    Inputs:
       error: Exception catched
    Outputs: None
    '''
    print("\n=== A-Maze-ing ===\n"
          "Ops! An error occurred:\n"
          f"└ {error}\n\n"
          "Please, solve it and run again.\n"
          "Press any key to finish.", file=sys.stderr)
    get_key()
    sys.exit(1)


def print_warning(warning: list[str]) -> None:
    '''
    Auxiliary function for warning message catching
    Inputs:
       warning: list[str] with warnings catched
    Output: None
    '''
    print("\n=== A-Maze-ing ===\n"
          "Ops! Some issues detected:")
    for item in warning:
        print(f"└ {item}")
    print("Don't Panic! You can play without 42 pattern.\n"
          "Press any key to continue.")
    get_key()


if __name__ == "__main__":
    # Setting variables
    wall_color = "33"
    show_solution = False
    regenerate = False
    playable = False
    selection = "_start"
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

        # Check if there are warnings from generate()
        if len(generator.warning) > 0:
            print_warning(generator.warning)

        write_output(maze_grid, config, solution_str)
    except Exception as error:
        exit_with_error(error)

    # Selection menu
    while selection != "7":
        prompt_menu = (
            f"\n=== A-Maze-ing === Seed {config.seed} - "
            f"Perfect: {config.perfect}\n"
            "1. Re-generate a new maze\n"
            "2. Show / hide the shortest path\n"
            "3. Switch mode (One Single Path / Playable board(Pac-Man)\n"
            "4. Rotate the wall colours\n"
            "5. Change theme\n"
            "6. Let's Play! :)\n"
            "7. Quit\n"
            "Select an option: "
        )
        # 1049h hide history of console, 25l hide the text bar
        print("\033[?1049h\033[?25l", end="")
        print("\033[2J\033[H", end="")

        # Print maze
        if selection == "_start":
            generator = MazeGenerator(config)
            maze_grid = generator.generate()
            solution_str = generator.solve()
            block_42 = generator.blocked_42
            write_output(maze_grid, config, solution_str)
        maze_visualizer(maze_grid, config, solution_str,
                        show_solution, wall_color, playable,
                        block_42, theme_selection)
        if selection != "6":
            print(prompt_menu, end="", flush=True)

        # show hide cursor on input
        print("\033[?25h", end="")
        selection = get_key()
        print("\033[?25l", end="")
        # 033[2J clean all console, [H put the cursor to top left
        print("\033[2J\033[H", end="")

        if selection == "1":
            config.seed = random.randint(0, 999999)
            selection = "_start"

        if selection == "2":
            show_solution = not show_solution
            selection = "_start"

        if selection == "3":
            config.perfect = not config.perfect
            selection = "_start"

        if selection == "4":
            prev = wall_color
            while prev == wall_color:
                wall_color = str(random.randint(31, 36))

        if selection == "5":
            theme_selection = "0"
            theme_prompt = "Select a theme: "
            while theme_selection not in ("123"):
                print("\033[2J\033[H", end="")
                print("\033[?25h", end="")
                maze_visualizer(maze_grid, config, solution_str,
                                show_solution, wall_color, playable,
                                block_42, theme_selection)
                print(f"\n=== A-Maze-ing === Seed {config.seed} "
                      f"Perfect: {config.perfect}\n")
                print_theme()
                print(f"{theme_prompt}")
                theme_selection = get_key()
                if theme_selection not in ("1", "2", "3"):
                    theme_prompt = "Invalid option. " \
                                   "Please select a valid theme: "

        if selection == "6":
            playable = True
            selection = "_start"
            print("\033[2J\033[H", end="")
            maze_visualizer(maze_grid, config, solution_str,
                            show_solution, wall_color, playable,
                            block_42, theme_selection)
            playable = False
        if selection not in "1234567" and selection != "_start":
            print("\033[2J\033[H", end="")
            print("\033[?25h", end="")
            print(f"\n=== A-Maze-ing === Seed {config.seed} "
                  f"Perfect: {config.perfect}\n"
                  f"Invalid option. Select from 1 to 7.\n"
                  "Press any key to continue.")
            get_key()
    print("\033[?1049l\033[?25h", end="")
