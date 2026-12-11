import os
import sys
from typing import Any

if os.name == "nt":
    import msvcrt
else:
    import termios
    import tty


def get_key() -> str:
    '''
    Read one byte from  user input
    Input: none
    Output: str (one character string)
    '''

    # Manual input
    player_input: str = ""
    if not sys.stdin.isatty():
        player_input = input("Add action: ").lower()

    else:
        fd = sys.stdin.fileno()
        old_term_settings = termios.tcgetattr(fd)
        try:
            tty.setcbreak(fd)
            player_input = sys.stdin.read(1).lower()
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_term_settings)
    return player_input


def silence_keyboard() -> list[Any] | None:
    '''
    Silence the keyboard input.
    Returns the current setup before Silence. Neded for restore function.
    '''
    if sys.stdin.isatty():
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        tty.setcbreak(fd)
        return old
    else:
        return None


def restore_silence_keyboard(old: list[Any] | None) -> None:
    '''
    Restore keyboard input.
    Input:
      old. Settings to be restored from silence_keyboard function
    Output: None.
    '''
    fd = sys.stdin.fileno()

    if old:
        termios.tcflush(fd, termios.TCIFLUSH)
        termios.tcsetattr(fd, termios.TCSADRAIN, old)
