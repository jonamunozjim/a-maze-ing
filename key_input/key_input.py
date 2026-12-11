import os
import sys
if os.name == "nt":
    import msvcrt
else:
    import termios
    import tty


def get_key() -> str:
    # Manual input
    player_input: str = ""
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


def silence_keyboard() -> int:
    '''
    Silence the keyboard input.

     if fd: silence fd defined. If not, silence current terminal

     Returns the current setup before silencing.
    '''
    if os.name != "nt" and sys.stdin.isatty():
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        tty.setcbreak(fd)
    return old


def restore_silence_keyboard(old: int) -> None:
    fd = sys.stdin.fileno()
    if os.name == "nt":
        while msvcrt.kbhit():
            msvcrt.getwch()
    else:
        termios.tcflush(fd, termios.TCIFLUSH)
        termios.tcsetattr(fd, termios.TCSADRAIN, old)
