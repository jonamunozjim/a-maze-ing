from mazegen import MazeConfig
import sys
import os
import time
from themes import set_theme
if os.name == "nt":
    import msvcrt
else:
    import termios
    import tty

    def get_key() -> str:
        # Manual input
        if not sys.stdin.isatty():
            player_input = input("Add direction followed by enter "
                                 "(W,A,S,D) or 'exit' to finish\n."
                                 "Action: ").lower()
        # Auto-Detect Windows OS
        elif os.name == "nt":
            player_input = msvcrt.getwch().lower()

        # Detect Non-Windows OS
        else:
            fd = sys.stdin.fileno()
            old_term_settings = termios.tcgetattr(fd)
            try:
                tty.setcbreak(fd)
                player_input = sys.stdin.read(1).lower()
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_term_settings)
        return player_input

    def print_grid(visual_grid: list[list[str]], wall_color: str,
                   theme: dict[str, str], color_42: str = "96") -> None:
        for row in visual_grid:
            for cell in row:
                start_color = "37"
                finish_color = "32"
                path_color = "96"
                if theme["pl_icon"] == ":)":
                    player_color = "43"
                else:
                    player_color = "0"
                if cell == theme["wall_icon"]:
                    color = wall_color
                elif cell == theme["entry_icon"]:
                    color = start_color
                elif cell == theme["exit_icon"]:
                    color = finish_color
                elif cell == "· ":
                    color = path_color
                elif cell == "42":
                    cell = "██"
                    color = color_42
                elif cell == theme["pl_icon"]:
                    color = player_color
                else:
                    color = "0"
                print(f"\033[{color}m{cell}\033[0m", end="")
            print("")

    def maze_visualizer(maze_grid: list[list[int]],
                        config: MazeConfig,
                        solution_str: str,
                        show_solution: bool,
                        wall_color: str,
                        playable: bool,
                        block_42: tuple[int, int],
                        theme_selection: str = 0
                        ) -> None:

        # Bitmask for each cardinal directions
        NORTH: int = 1  # 0001
        EAST: int = 2  # 0010
        SOUTH: int = 4  # 0100
        WEST: int = 8  # 1000
        # ALL_WALLS: int = 15  # 1111

        visual_grid: list[list[str]] = []
        theme = set_theme(theme_selection)
        # Fill complete walls grid
        for y in range(0, 2 * config.height + 1):
            row_visual: list[str] = []
            for x in range(0, 2 * config.width + 1):
                row_visual.append(theme["wall_icon"])
            visual_grid.append(row_visual)

        # Remove walls based on maze_grid
        for y in range(0, config.height):
            for x in range(0, config.width):
                cell = maze_grid[y][x]
                cy = 2 * y + 1
                cx = 2 * x + 1
                visual_grid[cy][cx] = "  "

                if not cell & NORTH:
                    visual_grid[cy-1][cx] = "  "

                if not cell & EAST:
                    visual_grid[cy][cx + 1] = "  "

                if not cell & SOUTH:
                    visual_grid[cy + 1][cx] = "  "

                if not cell & WEST:
                    visual_grid[cy][cx - 1] = "  "

        # Add entry and exit into visual_grid:
        visual_grid[2 * config.entry[1] + 1][
            2 * config.entry[0] + 1] = theme["entry_icon"]
        visual_grid[2 * config.exit[1] + 1][
            2 * config.exit[0] + 1] = theme["exit_icon"]
        # Reserve the cells for 42 block
        for x42, y42 in block_42:
            visual_grid[2 * y42 + 1][2 * x42 + 1] = "42"

        # Add solution path. Current_pos[0]:X, Current_pos[1]: Y
        if show_solution:
            current_pos: list[int] = [config.entry[0], config.entry[1]]
            for c in solution_str:
                # Store current pos as prev for intermediate space
                prev_x = current_pos[0]
                prev_y = current_pos[1]
                if "N" in c:
                    current_pos[1] -= 1
                elif "S" in c:
                    current_pos[1] += 1
                elif "E" in c:
                    current_pos[0] += 1
                elif "W" in c:
                    current_pos[0] -= 1
                visual_grid[prev_y + current_pos[1] + 1][
                    prev_x + current_pos[0] + 1] = "· "
                if (
                    theme["exit_icon"] not in visual_grid[2 * current_pos[1] + 1][
                        2 * current_pos[0] + 1]
                ):
                    visual_grid[2 * current_pos[1] + 1][
                        2 * current_pos[0] + 1] = "· "

        # Print grid
        print_grid(visual_grid, wall_color, theme)

        # Playable module
        player: list[int] = [config.entry[0], config.entry[1]]
        is_movement = False
        if playable:
            prompt = (
                "+-----------------------------------+\n"
                "|            How To Play            |\n"
                "+-----------------------------------+\n"
                "|                                   |\n"
                "|      [ W ]             [ ^ ]      |\n"
                "|   [A] [S] [D]       [<] [v] [>]   |\n"
                "|                                   |\n"
                "|   W / ^ : Up                      |\n"
                "|   S / v : Down                    |\n"
                "|   A / < : Lef                     |\n"
                "|   D / > : Right                   |\n"
                "+-----------------------------------+"
            )
            print(prompt)
        while playable:
            player_input = get_key()

            # Restore value before modify the cell with player value
            prev_player_x = player[0]
            prev_player_y = player[1]
            if is_movement:
                visual_grid[2 * prev_player_y + 1][2 * prev_player_x + 1] = prev_cell
                is_movement = False

            # if input = east
            if player_input == "d":
                if (player[0] + 1 < config.width
                        and not (maze_grid[player[1]][player[0] + 1] & WEST)):
                    player[0] += 1
                    is_movement = True
            # if input = west
            elif player_input == "a":
                if (player[0] - 1 >= 0
                        and not (maze_grid[player[1]][player[0] - 1] & EAST)):
                    player[0] -= 1
                    is_movement = True

            # if input = south
            elif player_input == "s":
                if (player[1] + 1 < config.height
                        and not (maze_grid[player[1] + 1][player[0]] & NORTH)):
                    player[1] += 1
                    is_movement = True

            # if input = north
            elif player_input == "w":
                if (player[1] - 1 >= 0
                        and not (maze_grid[player[1] - 1][player[0]] & SOUTH)):
                    player[1] -= 1
                    is_movement = True

            elif player_input == "0":
                playable = False

            # Write player symbol and backup previous value
            if is_movement:
                prev_cell = visual_grid[2 * player[1] + 1][2 * player[0] + 1]
                visual_grid[2 * player[1] + 1][
                    2 * player[0] + 1] = theme["pl_icon"]  # "■■" #"■"

                if prev_cell == theme["exit_icon"]:
                    colors42 = ["91", "96", "93", "95", "94"]
                    wall_color = "92"
                    playable = False

                    # Clean the how to play prompt and reset de console
                    total_lines = len(visual_grid) + len(prompt.splitlines())  # Len + prompt
                    print(f"\033[{total_lines}A\033[J", end="")
                    # silence keyboard
                    if os.name != "nt" and sys.stdin.isatty():
                        fd = sys.stdin.fileno()
                        old = termios.tcgetattr(fd)
                        tty.setcbreak(fd)

                    for i in range(15):
                        print_grid(visual_grid, wall_color,
                                   theme, colors42[i % len(colors42)])
                        print("\nCongratulations! You did it :)", flush=True)
                        time.sleep(0.1)
                        print(f"\033[{len(visual_grid) + 2}A", end="")
                    # remove the console prompt and reactivate keyboard
                    if os.name == "nt":
                        while msvcrt.kbhit():
                            msvcrt.getwch()
                    elif sys.stdin.isatty():
                        termios.tcflush(fd, termios.TCIFLUSH)
                        termios.tcsetattr(fd, termios.TCSADRAIN, old)
                    print_grid(visual_grid, wall_color, theme, "96")
                    print("\nCongratulations! You did it :)")
                    print("Press any key to continue.")
                    get_key()
                    print(f"\033[{len(visual_grid) + 3}A\033[J", end="")
                    print_grid(visual_grid, wall_color, theme, "96")
                else:
                    total_lines = len(visual_grid) + len(prompt.splitlines())
                    print(f"\033[{total_lines}A", end="")
                    print_grid(visual_grid, wall_color, theme)
                    print(prompt)
            if player_input == "0":
                total_lines = len(visual_grid) + len(prompt.splitlines())
                print(f"\033[{total_lines}A\033[J", end="")
                print_grid(visual_grid, wall_color, theme)
