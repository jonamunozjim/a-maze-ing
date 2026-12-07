from config_parser import MazeConfig, config_parser


def maze_generator(config: MazeConfig) -> list[list[int]]:

    maze_content: list[list[int]] = []
    visited: list[list[int]] = []
    pattern_42: list[list[int]] = [
        [1, 0, 0, 0, 1, 1, 1],
        [1, 0, 0, 0, 0, 0, 1],
        [1, 1, 1, 0, 1, 1, 1],
        [0, 0, 1, 0, 1, 0, 0],
        [0, 0, 1, 0, 1, 1, 1]
    ]

    #Init Maze with F
    for j in range(0, config.height):
        maze_row: list[int] = []
        maze_content.append(maze_row)
        for i in range(0, config.width):
            maze_row.append(15)

    #Init visited matrix.
    for j in range(0, config.height):
        visited_row: list[int] = []
        visited.append(0)
        for i in range(0, config.width):
            visited_row.append(0)

    #Add 42 patter as visited:
    if config.width < 9 or config.height < 7:
        print("Warning: 42 patter cannot be written")
    else:

        
    return maze_content

if __name__ == "__main__":
    config = config_parser()
    height = 15

    for i in range(0, 15):
        print(maze_generator(config)[i])