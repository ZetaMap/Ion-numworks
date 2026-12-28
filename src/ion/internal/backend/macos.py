"""The keys of macOS that don't type anything, like the arrows. It hides the others without a permission, but the terminal gives them."""
import os
from ctypes import CDLL, byref, c_int, c_uint64, create_string_buffer

from .base import Keyboard

carbon = CDLL("/System/Library/Frameworks/Carbon.framework/Carbon")


class MacKeyboard(Keyboard):
  def read_keys(self):
    keymap = create_string_buffer(16)
    carbon.GetKeys(keymap)
    keys = int.from_bytes(keymap, "little")
    return [f"@{code}" for code in range(128) if keys>>code & 1]

  def find_console(self):
    pid = self.parent(os.getpid())
    while pid > 1 and carbon.GetProcessForPID(pid, byref(c_uint64())): pid = self.parent(pid)  # until it's an application
    return pid

  def focus(self):
    process, pid = c_uint64(), c_int(-1)
    carbon.GetFrontProcess(byref(process))
    carbon.GetProcessPID(byref(process), byref(pid))
    return pid.value
