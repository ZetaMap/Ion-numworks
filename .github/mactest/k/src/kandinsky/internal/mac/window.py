"""The window on macOS, in the other python started by patcher.py."""
import os
from contextlib import suppress
from ctypes import CDLL, CFUNCTYPE, c_void_p
from subprocess import Popen
from threading import Thread
from time import sleep

from .memory import screen, state
from .. import draw

def follow():
  os.read(0, 1)  # until the script is killed
  state.opened = False
  sleep(1)
  os._exit(0)

with suppress(OSError): os.dup2(2, 1)
Thread(target=follow, daemon=True).start()
try:
  from ..gui import window
  objc, IGNORE = CDLL("/usr/lib/libobjc.A.dylib"), CFUNCTYPE(None, *[c_void_p]*3)(lambda *_: None)
  objc.objc_getClass.restype = objc.sel_registerName.restype = c_void_p

  class Window(window.Window):
    PHYSICAL = 24  # the low bits of the key codes depend on the modifiers held

    def open(self, title, icon):
      super().open(title, icon)
      self.root.after_idle(self.root.focus_force)  # macOS leaves the keyboard to the terminal
      # input methods hide the dead keys, like ^ on AZERTY
      objc.class_addMethod(c_void_p(objc.objc_getClass(b"TKContentView")), c_void_p(objc.sel_registerName(b"interpretKeyEvents:")), IGNORE, b"v@:@")
      self.root.createcommand("tk::mac::Quit", self.close)
      for side in "LR": self.root.bind(f"<KeyRelease-Meta_{side}>", self.release_all)  # nothing tells what is released during Command

    def browse(self, url):
      return Popen(["open", url])

    def ended(self):
      return state.ended

    def tick(self, *_):
      if not state.opened: self.close()
      if state.dirty: state.dirty, draw.screen[:], self.dirty = False, screen, True
      super().tick()
      state.os, state.ratio, state.frames, state.paused, state.keys = self.os, self.ratio, self.frames, self.paused, " ".join(self.keys.values()).encode()
      if not self.opened: state.opened = False

  Window().loop()
except Exception as e: state.keys = str(e).encode()[:999]
