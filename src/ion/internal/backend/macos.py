"""The keys held down in the windows of macOS."""
from Quartz import CGWindowListCopyWindowInfo, kCGNullWindowID, kCGWindowListOptionOnScreenOnly  # needed by pynput

from .listener import ListenerKeyboard


class MacKeyboard(ListenerKeyboard):
  def name(self, key):
    return super().name(key) or "^"  # dead key

  def window_pids(self):
    """Pids of the processes that have a window, the focused one first"""
    windows = CGWindowListCopyWindowInfo(kCGWindowListOptionOnScreenOnly, kCGNullWindowID) or ()
    return [window["kCGWindowOwnerPID"] for window in windows if window["kCGWindowLayer"] == 0]  # the others are the desktop, the dock, the menus...

  def focus(self):
    return next(iter(self.window_pids()), -1)
