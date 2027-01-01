"""The keyboard of the console or of the IDE running the script, only read when there is no kandinsky window."""
import os, sys
from warnings import warn

from .. import config


def alert(message):
  if config.WARNINGS: warn(message, RuntimeWarning, stacklevel=6)  # shown at the first keydown()

def pressed_keys():
  """Names of the keys held down."""
  return keyboard.pressed_keys()


if sys.platform == "win32": from .windows import WindowsKeyboard as SystemKeyboard
elif sys.platform == "linux": from .x11 import X11Keyboard as SystemKeyboard
# Platform not supported for focus, so the 'focus on only window' is disabled
else: from .listener import ListenerKeyboard as SystemKeyboard
keyboard = SystemKeyboard()

if not config.EVERYWHERE:
  if sys.platform not in ("win32", "linux"):
    alert(f"platform {sys.platform!r} not supported for focussed window inputs, the keys are read on entire system")
  # On wayland we cannot locate all windows due to "security reasons"
  elif os.environ.get("XDG_SESSION_TYPE") == "wayland":
    alert("Wayland is not fully supported, only the keys typed in the windows using X11 are read. To avoid this problem, please restart your session in X11 mode")
  # No valid (parent) window found!
  # Python probably started in no-shell-mode and/or by a task
  # So will not log python console inputs
  elif not keyboard.console_pid: alert("unable to find the window of the console, its keys will not be read")
# Check version of kandinsky to print an warning if is 'too old'
if "kandinsky" in sys.modules and "kandinsky.internal.core" not in sys.modules: alert("this version of kandinsky is outdated, please upgrade it")
