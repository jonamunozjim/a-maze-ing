def set_theme(selection: str = "0") -> dict[str,str]:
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
    print("Select theme (or empty for 1):\n"
          "1. Retro Terminal\n"
          "██S  :)      F██\n\n"
          "2.Galaxy------\n"
          "🌠🌑🚀  🪐🌠\n\n"
          "3.Space Invaders--\n"
          "  🟦🛸👾  🏁🟦  \n\n")

"""
def print_theme() -> None:
    print("Select theme (or empty for 1):\n"
          "1. Retro Terminal\n"
          "████████████████\n"
          "██S  :)      F██\n"
          "████████████████\n\n"
          "2.Galaxy------\n"
          "🌠🌠🌠🌠🌠🌠\n"
          "🌠🌑🚀  🪐🌠\n"
          "🌠🌠🌠🌠🌠🌠\n\n"
          "3.Space Invaders--\n"
          "  🟦🟦🟦🟦🟦🟦  \n"
          "  🟦🛸👾  🏁🟦  \n"
          "  🟦🟦🟦🟦🟦🟦  \n\n")
          """