"""The keys held down in the windows of macOS."""
from pynput.keyboard import Listener
from Quartz import CGWindowListCopyWindowInfo, kCGNullWindowID, kCGWindowListOptionOnScreenOnly  # needed by pynput

from .base import Keyboard


class MacKeyboard(Keyboard):
  def __init__(self):
    super().__init__()
    self.pressed = {}  # physical key: its name
    listener = Listener(self.press, self.release)
    listener.start()
    listener.wait()

  def press(self, key):
    if key is None: return  # because the key can be None in some cases
    self.pressed[getattr(key, "vk", key)] = getattr(key, "char", None) or getattr(key, "name", None) or "^"  # dead key

  def release(self, key):
    self.pressed.pop(getattr(key, "vk", key), None)

  def read_keys(self):
    return [*self.pressed.values()]

  def window_pids(self):
    """Pids of the processes that have a window, the focused one first"""
    windows = CGWindowListCopyWindowInfo(kCGWindowListOptionOnScreenOnly, kCGNullWindowID) or ()
    return [window["kCGWindowOwnerPID"] for window in windows if window["kCGWindowLayer"] == 0]  # the others are the desktop, the dock, the menus...

  def focus(self):
    return next(iter(self.window_pids()), -1)
