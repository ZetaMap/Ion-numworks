"""What draws the window and its menus: GTK on Linux, tkinter elsewhere."""
import sys
from shutil import which

try: from .gtk import Interface
except OSError:
  try: from .tk import Interface
  except ImportError as e:
    gtk = "apt install libgtk-3-0", "dnf install gtk3", "pacman -S gtk3", "zypper install libgtk-3-0", "apk add gtk+3.0 font-dejavu"
    e.msg = "tkinter is not installed, "
    if sys.platform == "win32": e.msg += "reinstall python with its optional features"
    elif sys.platform == "darwin": e.msg += "install it with 'brew install python-tk'"
    else: e.msg += "nor GTK 3, install it with " + next((f"'sudo {line}'" for line in gtk if which(line.split()[0])), "your package manager")
    raise
