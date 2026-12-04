from dataclasses import dataclass


@dataclass
class MazeConfig:
    width: int = 0
    height: int = 0
    entry: tuple[int, int] = (0, 0)
    exit: tuple[int, int] = (0, 0)
    output_file: str = ""
    perfect: bool = False
    seed: int | None = None


def config_parser(path: str = "config.txt") -> MazeConfig:
    """
    Check output.txy and return a dict with key, value

    path: filepath for config.txt

    Return:
    MazeConfig with all needed maze parameters

    """

    maze_config = MazeConfig()
    maze_data: dict[str, str] = {}
    mandatory_keys = ("WIDTH", "HEIGHT", "ENTRY",
                      "EXIT", "OUTPUT_FILE", "PERFECT")
    
    try:
        with open(path, "r") as file_config:
            for line in file_config:
                line = line.strip()
                if line and not line.startswith("#"):
                    if "=" not in line:
                        raise ValueError("Error: line does not contain '='")
                    key, value = line.split("=")
                    maze_data[key.strip()] = value.strip()
    except FileNotFoundError as error:
        print(error)

    # CHECK IF ALL MANDATORY KEYS ARE IN CONFIG.TXT
    for item in mandatory_keys:
        if item not in maze_data:
            raise KeyError(f"Mandatory value {item} not in config.txt file)")

    # Check if values are valid and fill the MAZE_CONFIG
    maze_config.width = int(maze_data["WIDTH"])
    if maze_config.width <= 0:
        raise ValueError("Widh cannot be lower or equal to 0")
    maze_config.height = int(maze_data["HEIGHT"])
    if maze_config.height <= 0:
        raise ValueError("Height cannot be lower or equal to 0")
    maze_config.entry = (int(maze_data["ENTRY"].split(",")[0]),
                 int(maze_data["ENTRY"].split(",")[1]))
    maze_config.exit = (int(maze_data["EXIT"].split(",")[0]),
                int(maze_data["EXIT"].split(",")[1]))
    maze_config.output_file = maze_data["OUTPUT_FILE"]
    if maze_data["PERFECT"] == "True":
        maze_config.perfect = True
    elif maze_data["PERFECT"] == "False":
        maze_config.perfect = False
    else:
        raise ValueError("Invalid 'PERFECT' key value. It must be 'True' or 'False'")
    if "SEED" in maze_data:
        maze_config.seed = int(maze_data["SEED"])


    return maze_config


if __name__ == "__main__":

    try:
        file_txt = config_parser()
        print(f"width: {file_txt.width}")
        print(f"height: {file_txt.height}")
        print(f"entry: {file_txt.entry}")
        print(f"exit: {file_txt.exit}")
        print(f"output_file: {file_txt.output_file}")
        print(f"perfect: {file_txt.perfect}")
        print(f"seed: {file_txt.seed}")

    except Exception as error:
        print(error)

