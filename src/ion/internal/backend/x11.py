"""The keys held down in the X11 windows, including the ones that Wayland runs through XWayland."""
from contextlib import suppress

from Xlib import X
from Xlib.display import Display
from Xlib.error import XError

from .listener import ListenerKeyboard


class X11Keyboard(ListenerKeyboard):
  def __init__(self):
    self.display = Display()
    self.root = self.display.screen().root
    super().__init__()

  def physical(self, key):
    return self.keycode(key.vk) if getattr(key, "vk", None) else key  # X11 identifies the keys by what they type

  def keycode(self, symbol):
    return min(self.display.keysym_to_keycodes(symbol), default=(0, 0))[0]  # some symbols are also on special keys

  def digit(self, code):
    row = self.keycode(code)-9
    if 0 < row < 11 and self.root.query_pointer().mask & 3 == 2: return str(row%10)  # caps lock gives the digits of AZERTY

  def read_property(self, window, name):
    """Values of a property of the window"""
    found = None
    with suppress(XError): found = window.get_full_property(self.display.intern_atom(name), X.AnyPropertyType)  # catch the case of a not valid window
    return found.value if found else []

  def owner(self, window):
    return next(iter(self.read_property(self.display.create_resource_object("window", window), "_NET_WM_PID")), 0)

  def window_pids(self):
    return {self.owner(window) for window in self.read_property(self.root, "_NET_CLIENT_LIST")}

  def parent(self, pid):
    with suppress(FileNotFoundError):  # only on Linux
      with open(f"/proc/{pid}/stat") as stat: return int(stat.read().rpartition(")")[2].split()[1])
    return super().parent(pid)

  def focus(self):
    active = self.read_property(self.root, "_NET_ACTIVE_WINDOW")  # empty if the window manager doesn't tell it, 0 for a window of Wayland
    return self.owner(active[0]) if any(active) else -len(active)
