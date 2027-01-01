"""What is common to all the ways to read the keyboard."""
import os, sys
from time import monotonic

from .. import config


class Keyboard:
  """
  Base class of the keyboards

  read_keys() must be overridden, and the following methods too when the keys can come from any window:
    - window_pids()
    - focus()
    - parent(pid)
  """

  held, expiry = [], 0
  kandinsky, next_check = False, 0  # whether its window has been found

  def __init__(self):
    self.console_pid = self.find_console()

  def pressed_keys(self):
    """Names of the keys held down, if they are for the kandinsky window or, without it, for the one of the terminal or of the IDE"""
    kandinsky = "kandinsky" in sys.modules
    if kandinsky and monotonic() > self.next_check: self.check_kandinsky()
    if monotonic() > self.expiry:
      self.held = self.read_keys()
      if self.held and not config.EVERYWHERE and self.focus() not in (0, os.getpid(), *[self.console_pid]*(config.CONSOLE or not kandinsky)): self.held = []
      self.expiry = monotonic()+config.REFRESH
    return self.held

  def check_kandinsky(self):
    """Check if the window still exists, to stop the script properly"""
    found = os.getpid() in self.window_pids()
    if self.kandinsky and not found: raise KeyboardInterrupt("RuntimeError: kandinsky window destroyed")
    self.kandinsky, self.next_check = found, monotonic()+.1

  def find_console(self):
    """Pid of the closest parent process with a window: the terminal or the IDE"""
    # Python probably started by another process, in this mode, python don't have 'real' window
    # So try going back in the parent processes to find a valid window
    pids, pid = self.window_pids(), os.getpid()
    for _ in range(20 if pids else 0):  # Loop limit to avoid infinite loop
      pid = self.parent(pid)
      if not pid or pid in pids: return pid  # 0 is not a valid PID (0 is the kernel itself)

  def read_keys(self):
    """Names of all the keys held down, in any window"""
    raise NotImplementedError

  def window_pids(self):
    """Pids of the processes that have a window, 0 for the ones that hide it"""
    return set()

  def parent(self, pid):
    """Pid of the process that started this one"""
    raise NotImplementedError

  def focus(self):
    """Pid of the process whose window has the focus, 0 if it hides it, -1 if there is no window"""
    return 0
