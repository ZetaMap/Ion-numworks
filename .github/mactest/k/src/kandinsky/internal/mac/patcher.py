"""
Patch the module for MacOS. Redefine the window of Core.

Since it's the only bone that doesn't accept the method I use to make a GUI (it wants the windows in the main thread, but the
one of the script is busy), the window opens in the main thread of another python. This one only copies what they need to share.
"""
import os, sys
from subprocess import PIPE, Popen
from threading import main_thread
from time import sleep

from .memory import file, screen, state
from .. import config, draw

CHILD = """import signal, sys, types
signal.signal(signal.SIGINT, signal.SIG_IGN)
sys.modules["window"] = package = types.ModuleType("window")
package.__path__ = sys.argv[1:]
import window.mac.window"""  # internal/, without the __init__.py of kandinsky


class Window:
  os, ratio, frames, paused, opened, dirty, keys = config.OS_MODE, 0, 0, False, False, True, {}

  def __init__(self):
    if getattr(sys, "frozen", False): raise RuntimeError("kandinsky needs a real python to open its window")
    self.opened = state.opened = True
    self.process = Popen([sys.executable, "-S", "-c", CHILD, os.path.dirname(os.path.dirname(__file__))], stdin=PIPE, stdout=file)  # the window closes with stdin

  def loop(self):
    while self.process.poll() is None:
      if self.dirty: self.dirty, screen[:], state.dirty = False, draw.screen, True
      if not (self.opened and state.opened): self.opened = state.opened = False
      state.ended = not main_thread().is_alive()
      self.os, self.ratio, self.frames, self.paused = state.os, state.ratio, state.frames, state.paused
      self.keys = dict(enumerate(state.keys.decode().split()))
      sleep(.01)
    if not state.frames: raise RuntimeError(state.keys.decode())

  def close(self):
    self.opened = False
