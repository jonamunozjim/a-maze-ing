from config_parser import MazeConfig, config_parser


def maze_generator(config: MazeConfig) -> list[list[int]]:

    maze_content: list[list[int]] = []

    #Init Maze with F
    for j in range(0, config.height):
        maze_row: list[int] = []
        maze_content.append(maze_row)
        for i in range(0, config.width):
            maze_row.append(15)
    return maze_content

if __name__ == "__main__":
    config = config_parser()
    height = 15

    for i in range(0, 15):
        print(maze_generator(config)[i])