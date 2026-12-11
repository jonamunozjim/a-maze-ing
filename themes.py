def set_theme(selection: str = "0") -> dict[str, str]:
    '''
    Create a dict with the needed icons to be used in maze_visualizer.
    Input:
       selection: user theme selection.
    Output: dict with the needed icons based on user selection.
    '''
    theme: dict[str, str] = {}
    if selection == "2":
        theme["pl_icon"] = "🚀"
        theme["wall_icon"] = "🌠"
        theme["entry_icon"] = "🌑"
        theme["exit_icon"] = "🪐"
    elif selection == "3":
        theme["pl_icon"] = "👾"
        theme["wall_icon"] = "🟦"
        theme["entry_icon"] = "🛸"
        theme["exit_icon"] = "🏁"
    else:
        theme["pl_icon"] = ":)"
        theme["wall_icon"] = "██"
        theme["entry_icon"] = "S "
        theme["exit_icon"] = "F "
    return theme


def print_theme() -> None:
    '''
    Print the available themes in the catalog
    Input: None
    Output: None
    '''
    print("1. Retro Terminal\n"
          "██S  :)      F██\n\n"
          "2.Galaxy------\n"
          "🌠🌑🚀  🪐🌠\n\n"
          "3.Space Invaders--\n"
          "  🟦🛸👾  🏁🟦  \n\n")
