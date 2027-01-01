"""The keyboard of the console or of the IDE running the script, only read when there is no kandinsky window."""
import os, sys
from contextlib import suppress
from warnings import warn

from .. import config


def alert(message):
  if config.WARNINGS: warn(message, RuntimeWarning, stacklevel=6)  # shown at the first keydown()

def pressed_keys():
  """Names of the keys held down."""
  return [name for backend in backends for name in backend.pressed_keys()]


backends = []
if sys.platform == "win32":
  from .windows import WindowsKeyboard
  backends.append(windows := WindowsKeyboard())
  # No valid (parent) window found!
  # Python probably started in no-shell-mode and/or by a task
  # So will not log python console inputs
  if not (windows.console_pid or config.EVERYWHERE): alert("unable to find the window of the console, its keys will not be read")
elif sys.platform == "linux":
  console = nameless = foreground = False
  with suppress(ImportError):  # pynput needs a graphical server
    from .x11 import X11Keyboard
    backends.append(x11 := X11Keyboard())
    # Tkinter do not set window property '_NET_WM_PID', so IDLE and Thonny do not tell that they own their window
    console, nameless = x11.console_pid, 0 in x11.window_pids()
  with suppress(OSError): foreground = os.tcgetpgrp(0 if os.isatty(0) else 1) == os.getpgrp()
  # On wayland we cannot locate all windows due to "security reasons", so read the terminal itself
  if foreground and not console:
    from .terminal import TerminalKeyboard
    backends.append(TerminalKeyboard())
  elif not (console or nameless or config.EVERYWHERE):
    with suppress(Exception): import kandinsky
    alert("the keys cannot be read here, " + ("type them in the kandinsky window" if "kandinsky" in sys.modules else
          "run the script in a terminal or install kandinsky, to type them in its window"))
else:
  # Platform not supported for focus, so the 'focus on only window' is disabled
  from .listener import ListenerKeyboard
  backends.append(ListenerKeyboard())
  if not config.EVERYWHERE: alert(f"platform {sys.platform!r} not supported for focussed window inputs, the keys are read on entire system")
# Check version of kandinsky to print an warning if is 'too old'
if "kandinsky" in sys.modules and "kandinsky.internal.core" not in sys.modules: alert("this version of kandinsky is outdated, please upgrade it")
