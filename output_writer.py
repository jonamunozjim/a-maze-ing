from mazegen import MazeConfig


def write_output(maze_grid: list[list[int]],
                 config: MazeConfig,
                 solution_str: str
                 ) -> None:
    '''
    Exports the maze_grid to hex in output_file from config.txt
    Input:
       maze_grid: maze generated.
       config: MazeConfig from config.txt
       solution_str: solution for maze_grid
    Output: None
    '''
    maze_hex: list[str] = []
    # Convert grid to HEX
    for row in maze_grid:
        hex_line = ""
        for cell in row:
            hex_line += f"{cell:X}"
        maze_hex.append(hex_line)

    with open(config.output_file, "w") as file:
        for hex_row in maze_hex:
            file.write(f"{hex_row}\n")
        file.write("\n"
                   f"{config.entry[0]},{config.entry[1]}\n"
                   f"{config.exit[0]},{config.exit[1]}\n"
                   f"{solution_str}\n"
                   )
    return
