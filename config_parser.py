from mazegen import MazeConfig


def config_parser(path: str = "config.txt",
                  manual_input: bool = False) -> MazeConfig:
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
    optional_keys = ("SEED",)

    if manual_input:
        maze_data["WIDTH"] = input("Add width (int): ")
        maze_data["HEIGHT"] = input("Add height (int): ")
        maze_data["ENTRY"] = input("Add Entry (int, int): ")
        maze_data["EXIT"] = input("Add Exit (int, int): ")
        maze_data["OUTPUT_FILE"] = input("Add Outputfile (str *.txt): ")
        maze_data["PERFECT"] = input("Add Perfect "
                                     "(bool: True/False): ").lower()
        value_seed = input("(Optional) Add Seed (int or keep empty): ").lower()
        if value_seed:
            maze_data["SEED"] = value_seed
    else:
        with open(path, "r") as file_config:
            for line in file_config:
                line = line.strip()
                if line and not line.startswith("#"):
                    if "#" in line:
                        raise ValueError("Error: in-line are not accepted")
                    if "=" not in line:
                        raise ValueError("Error: line does not contain '='")
                    key, value = line.split("=", 1)
                    if key.strip() in maze_data:
                        raise ValueError(f"Error: duplicated '{key}'"
                                         f"in config.txt")
                    maze_data[key.strip()] = value.strip()

    # Check if all mandatory items are in config txt file
    for item in mandatory_keys:
        if item not in maze_data:
            raise KeyError(f"Mandatory value {item} not in config.txt file)")

    # Check invalid key values in "config.txt"
    for item in maze_data.keys():
        if item not in mandatory_keys + optional_keys:
            raise ValueError(f"Invalid data '{item}' in config.txt")

    # Width and height validation
    maze_config.width = int(maze_data["WIDTH"])
    if maze_config.width <= 0:
        raise ValueError("Widh cannot be lower or equal to 0")
    maze_config.height = int(maze_data["HEIGHT"])
    if maze_config.height <= 0:
        raise ValueError("Height cannot be lower or equal to 0")
    entry_tuple = maze_data["ENTRY"].split(",")
    exit_tuple = maze_data["EXIT"].split(",")
    if len(entry_tuple) != 2:
        raise ValueError("Wrong Entry format. It must be x,y (ex: 0,0)")
    if len(exit_tuple) != 2:
        raise ValueError("Wrong Exit format. It must be x,y (ex: 3,10)")
    maze_config.entry = (int(entry_tuple[0]),
                         int(entry_tuple[1]))
    maze_config.exit = (int(exit_tuple[0]),
                        int(exit_tuple[1]))

    # Entry, Exit validation
    if maze_config.entry[0] < 0 or maze_config.entry[1] < 0:
        raise ValueError("Entry coordenates cannot be lower to 0,0")
    if maze_config.exit[0] < 0 or maze_config.exit[1] < 0:
        raise ValueError("Exit coordenates cannot be lower to 0,0")
    if maze_config.entry == maze_config.exit:
        raise ValueError("Entry and exit coordinates must be different")
    if (maze_config.entry[0] >= maze_config.width
            or maze_config.entry[1] >= maze_config.height):
        raise ValueError("Entry coordenates is out of maze")
    if (maze_config.exit[0] >= maze_config.width
            or maze_config.exit[1] >= maze_config.height):
        raise ValueError("Exit coordenates is out of maze")

    # Output file validation
    maze_config.output_file = maze_data["OUTPUT_FILE"]
    if maze_config.output_file == "":
        raise ValueError("Output file name is empty")
    if maze_data["PERFECT"].capitalize() == "True":
        maze_config.perfect = True
    elif maze_data["PERFECT"].capitalize() == "False":
        maze_config.perfect = False
    else:
        raise ValueError("Invalid 'PERFECT' key value. It must be "
                         "'True' or 'False'")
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
