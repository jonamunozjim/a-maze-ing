from mazegen import MazeConfig
import sys, os
if os.name == "nt":
    import msvcrt
else:
    import termios, tty

def get_key() -> str:
    #Manual input
    if not sys.stdin.isatty():
        player_input = input("Add direction followed by enter "
                            "(W,A,S,D) or 'exit' to finish\n."
                            "Action: ").lower()
    # Here windows/OS
    elif os.name == "nt":
        player_input = msvcrt.getwch().lower()
            
    else:
        fd = sys.stdin.fileno()
        old_term_settings = termios.tcgetattr(fd)
        try:
            tty.setcbreak(fd)
            player_input = sys.stdin.read(1).lower()
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_term_settings)
    return player_input


def print_grid(visual_grid: list[list[str]], wall_color: str) -> None:
    for row in visual_grid:
        for cell in row:
            reset_color =  "0"
            start_color = "37"
            finish_color = "32"
            path_color = "96"
            color_42 = "32"
            player_color = "93"
            if cell == "█":
                color = wall_color
            elif cell == "S":
                color = start_color
            elif cell == "F":
                color = finish_color
            elif cell == "o":
                color = path_color
            elif cell == "#":
                color = color_42
            elif cell == "■":
                color = player_color
            else:
                color = "0"
            print(f"\033[{color}m{cell}\033[0m", end="")
        print("")
    if wall_color == "5;92":
        print("\nCongratulations! You did it :)\n"
              "Press any key to continue.")
        get_key()
        print("\033[H")

def maze_visualizer(maze_grid: list[list[int]],
                    config: MazeConfig,
                    solution_str: str,
                    show_solution: bool,
                    wall_color: str,
                    playable: bool
) -> None:
    
    # Bitmask for each cardinal directions
    NORTH: int = 1  # 0001
    EAST: int = 2  # 0010
    SOUTH: int = 4  # 0100
    WEST: int = 8  # 1000
    ALL_WALLS: int = 15  # 1111

    visual_grid: list[list[str]] = []

    # sprite_cell: dict[str, str] = {"X": "█", "O": " "}

    # Fill complete walls grid
    for y in range(0, 2 * config.height + 1):
        row_visual: list[str] = []
        for x in range(0, 2 * config.width + 1):
            row_visual.append("█")
        visual_grid.append(row_visual)

    # Remove walls based on maze_grid
    for y in range(0, config.height):
        for x in range(0, config.width):
            cell = maze_grid[y][x]
            cy = 2 * y + 1
            cx = 2 * x + 1
            visual_grid[cy][cx] = " "

            if not cell & NORTH:
                visual_grid[cy-1][cx] = " "

            if not cell & EAST:
                visual_grid[cy][cx + 1] = " "

            if not cell & SOUTH:
                visual_grid[cy + 1][cx] = " "

            if not cell & WEST:
                visual_grid[cy][cx - 1] = " "

    # Add entry and exit into visual_grid:
    visual_grid[2 * config.entry[1] + 1][2 * config.entry[0] + 1] = "S"
    visual_grid[2 * config.exit[1] + 1][2 * config.exit[0] + 1] = "F"


    # Add solution path. Current_pos[0]:X, Current_pos[1]: Y
    if show_solution:
        current_pos: list[int] = [config.entry[0], config.entry[1]] 
        for c in solution_str:
                # Store current pos as prev for intermediate space
                prev_x = current_pos[0]
                prev_y = current_pos[1]
                if "N" in c:
                        current_pos[1] -= 1
                elif "S" in c: current_pos[1] += 1
                elif "E" in c: current_pos[0] += 1
                elif "W" in c: current_pos[0] -= 1
                visual_grid[prev_y + current_pos[1] + 1][prev_x + current_pos[0] + 1] = "·"
                if "F" not in visual_grid[2 * current_pos[1] + 1][2 * current_pos[0] + 1]:
                        visual_grid[2 * current_pos[1] + 1][2 * current_pos[0] + 1] = "·"

    # Print grid
    print_grid(visual_grid, wall_color)

    # Playable module
    player: list[int] = [config.entry[0], config.entry[1]]
    is_movement = False
    while playable:
            
            player_input = get_key()
            #Restore value before modify the cell with player value
            prev_player_x = player[0]
            prev_player_y = player[1]
            if is_movement:
                visual_grid[2 * prev_player_y + 1][2 * prev_player_x + 1] = prev_cell
                is_movement = False

            #if input = east
            if player_input == "d":
                if player[0] + 1 < config.width and not (maze_grid[player[1]][player[0] + 1] & WEST):
                        player[0] += 1
                        is_movement = True
            # if input = west
            elif player_input == "a":
                if player[0] - 1 >= 0 and not (maze_grid[player[1]][player[0] - 1] & EAST):
                 player[0] -= 1
                 is_movement = True


            #if input = south
            elif player_input == "s":
                if player[1] + 1 < config.height and not (maze_grid[player[1] + 1][player[0]] & NORTH):
                 player[1] += 1
                 is_movement = True

            # if input = north
            elif player_input == "w":
                if player[1] - 1 >= 0 and not (maze_grid[player[1] - 1][player[0]] & SOUTH):
                 player[1] -= 1
                 is_movement = True

            elif player_input == "0":
                playable = False
            
            # Write player symbol and backup previous value
            if is_movement:
                prev_cell = visual_grid[2 * player[1] + 1][2 * player[0] + 1]
                visual_grid[2 * player[1] + 1][2 * player[0] + 1] = "■"
                print("\033[H")

                if prev_cell == "F":
                    prev_wall_color = wall_color
                    wall_color = "5;92"
                    playable = False
                    print_grid(visual_grid, "5;92")

                else:
                    print_grid(visual_grid, wall_color)
                    print("Press W,A,S,D")
            if player_input == "0":
                print("\033[H")