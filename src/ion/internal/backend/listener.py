"""The keys held down, told by pynput."""
from pynput.keyboard import Listener

from .base import Keyboard


class ListenerKeyboard(Keyboard):
  """The methods of Keyboard must be overridden too, to only read the keys of the right windows"""

  def __init__(self):
    super().__init__()
    self.pressed = {}  # physical key: its name
    listener = Listener(self.press, self.release)
    listener.start()
    listener.wait()

  def press(self, key):
    if key is not None: self.pressed[self.physical(key)] = self.name(key)  # because the key can be None in some cases

  def release(self, key):
    if key is not None: self.pressed.pop(self.physical(key), None)

  def read_keys(self):
    return [*self.pressed.values()]

  def physical(self, key):
    """What identifies the key, whatever it types"""
    return getattr(key, "vk", key)

  def name(self, key):
    """What the key types, or its name"""
    name = self.digit(getattr(key, "vk", None) or 0) or getattr(key, "char", None) or getattr(key, "name", None) or ""
    return chr(ord(name)+96) if "" < name < " " else name.lower()  # ctrl changes the letters on Windows

  def digit(self, code):
    """Digit of the keys that pynput doesn't know well"""
