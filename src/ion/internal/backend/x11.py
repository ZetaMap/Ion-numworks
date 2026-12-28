"""The keys held down in the X11 windows, including the ones that Wayland runs through XWayland."""
from contextlib import suppress
from ctypes import CDLL, CFUNCTYPE, POINTER, byref, c_char_p, c_int, c_long, c_uint, c_ulong, c_void_p, create_string_buffer

from .base import Keyboard

x11 = CDLL("libX11.so.6")
x11.XOpenDisplay.restype = c_void_p
x11.XDefaultRootWindow.restype = x11.XInternAtom.restype = c_ulong
x11.XKeysymToString.argtypes, x11.XKeysymToString.restype = [c_ulong], c_char_p
x11.XGetWindowProperty.argtypes = [c_void_p, c_ulong, c_ulong, c_long, c_long, c_int, c_ulong, *[c_void_p]*5]
x11.XSetErrorHandler(ignore := CFUNCTYPE(c_int, c_void_p, c_void_p)(lambda *_: 0))  # catch the case of a not valid window, closed between two requests


class X11Keyboard(Keyboard):
  def __init__(self):
    self.display = c_void_p(x11.XOpenDisplay(None))
    if not self.display: raise OSError("no X11 server")
    self.root = c_ulong(x11.XDefaultRootWindow(self.display))
    super().__init__()

  def read_keys(self):
    keymap, state = create_string_buffer(32), c_uint()
    x11.XQueryKeymap(self.display, keymap)
    keys = int.from_bytes(keymap, "little")
    if not keys: return []
    x11.XQueryPointer(self.display, self.root, *[byref(c_ulong())]*6, byref(state))
    return [self.name(code, state.value) for code in range(8, 256) if keys>>code & 1]

  def name(self, code, state):
    if state&3 == 2 and 10 <= code < 20: return str((code-9)%10)  # caps lock gives the digits of AZERTY
    symbol = c_ulong()
    x11.XkbLookupKeySym(self.display, code, state, byref(c_uint()), byref(symbol))
    symbol = symbol.value
    if 32 < symbol < 127 or 0xffaa <= symbol <= 0xffb9: return chr(symbol & 127)
    return (x11.XKeysymToString(symbol) or b"").decode()

  def read_property(self, window, name):
    """Values of a property of the window"""
    count, data = c_ulong(), POINTER(c_ulong)()
    x11.XGetWindowProperty(self.display, window, x11.XInternAtom(self.display, name, 0), 0, 1024, 0, 0,
                           byref(c_ulong()), byref(c_int()), byref(count), byref(c_ulong()), byref(data))
    values = data[:count.value] if data else []
    x11.XFree(data)
    return values

  def owner(self, window):
    return next(iter(self.read_property(window, b"_NET_WM_PID")), 0)

  def window_pids(self):
    return {self.owner(window) for window in self.read_property(self.root, b"_NET_CLIENT_LIST")}

  def parent(self, pid):
    with suppress(FileNotFoundError):  # only on Linux
      with open(f"/proc/{pid}/stat") as stat: return int(stat.read().rpartition(")")[2].split()[1])
    return super().parent(pid)

  def focus(self):
    active = self.read_property(self.root, b"_NET_ACTIVE_WINDOW")  # empty if the window manager doesn't tell it, 0 for a window of Wayland
    return self.owner(active[0]) if any(active) else -len(active)
