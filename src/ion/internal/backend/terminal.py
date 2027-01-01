"""The keys typed in the terminal itself, where nothing else can read them: with Wayland, macOS, SSH, tmux or a bare console.

The terminals that know the keyboard protocol of kitty tell when a key is pressed and released. The others only repeat
the character of the key that is held: it is considered released when it stops.
"""
import atexit, os, re, termios, tty
from contextlib import suppress
from ctypes import CFUNCTYPE, c_int, c_void_p, cast, pythonapi
from math import inf
from select import select
from signal import SIGINT, pthread_kill
from subprocess import PIPE, Popen
from threading import Event, Lock, Thread, main_thread
from time import monotonic

from .base import Keyboard
from .. import config

FOCUS = b"\x1b[?1004h", b"\x1b[?1004l"  # to start and stop telling when the window gets or loses the focus
KITTY = b"\x1b[>30u"+FOCUS[0], FOCUS[1]+b"\x1b[<u"  # and every key, with its release and its text
GUARD = 'read _ || { printf "$0"; stty sane; } <&1'  # runs until the script is killed, or tells that it has finished
TOKEN = re.compile(r"\x1b\[(\d*)(?::\d*)?:?(\d*);?(\d*):?(\d*);?(\d*)[\d:]*([A-Za-z~])|\x1bO(.)|\x1b?(.)", re.S)


class TerminalKeyboard(Keyboard):
  exact = False  # whether the terminal tells when the keys are released
  accessibility, protocol = None, (b"", b"")

  def __init__(self):
    super().__init__()
    self.file = os.open("/dev/tty", os.O_RDWR)
    self.original = termios.tcgetattr(self.file)
    tty.setcbreak(self.file)
    self.raw = termios.tcgetattr(self.file)
    self.reading, self.turn, self.pressed = Event(), Lock(), {}  # pressed: name of each key, and when it is considered released
    atexit.register(self.stop)
    self.hook = CFUNCTYPE(c_int)(self.stop)
    c_void_p.in_dll(pythonapi, "PyOS_InputHook").value = cast(self.hook, c_void_p).value  # called before waiting for a line
    self.exact = self.ask()
    if self.exact: self.protocol = KITTY
    elif "WAYLAND_DISPLAY" in os.environ:
      with suppress(OSError):
        from .accessibility import AccessibilityKeyboard
        self.accessibility, self.protocol = AccessibilityKeyboard(), FOCUS
    self.start()
    Thread(target=self.listen, name="Ion", daemon=True).start()

  def ask(self):
    """Whether the terminal knows the protocol: only then does it answer the first question, but always the second one"""
    answer = b""
    os.write(self.file, b"\x1b[?u\x1b[c")
    while not answer.endswith(b"c") and select([self.file], [], [], .5)[0]: answer += os.read(self.file, 64)
    return b"u" in answer

  def start(self):
    # macOS doesn't let another session use a file opened from /dev/tty
    self.guard = Popen(["sh", "-c", GUARD, self.protocol[1]], stdin=PIPE, stdout=0 if os.isatty(0) else 1, start_new_session=True)
    termios.tcsetattr(self.file, termios.TCSAFLUSH, self.raw)
    os.write(self.file, self.protocol[0])
    self.reading.set()

  def stop(self):
    """Give the terminal back to the shell, to input() or to the interactive prompt, until the next keydown()"""
    if self.reading.is_set():
      with self.turn: self.reading.clear()
      self.pressed.clear()
      if self.accessibility: self.accessibility.set_focus(False)
      os.write(self.file, self.protocol[1])
      self.guard.communicate(b"\n")
    if termios.tcgetattr(self.file) == self.raw: termios.tcsetattr(self.file, termios.TCSAFLUSH, self.original)
    return 0

  def read_keys(self):
    if not self.reading.is_set(): self.start()
    if self.accessibility and self.accessibility.heard: return self.accessibility.read_keys()
    now = monotonic()
    return [name for name, end in [*self.pressed.values()] if end > now]

  def listen(self):
    data = b"\n"
    while data:  # until the terminal is closed
      self.reading.wait()
      select([self.file], [], [])
      with self.turn:
        if self.reading.is_set(): data = os.read(self.file, 1024)
        else: continue
      for token in TOKEN.finditer(data.decode(errors="ignore")): self.handle(*token.groups(""))

  def handle(self, code, base, modifiers, event, text, end, letter, char):
    if end in ("I", "O"):
      if self.accessibility: self.accessibility.set_focus(end == "I")
      return self.pressed.clear()  # keys released in another window are not reported
    if self.accessibility and not self.accessibility.pressed: self.accessibility.heard = False  # the service didn't tell this key
    modifiers = int(modifiers or 1)-1
    if char:
      code, end = str(ord(char)), "u"
      if "\0" < char < "\x1b" and char not in "\b\t\n\r": code, modifiers = str(ord(char)+96), 4
      elif char.isupper(): modifiers = 1  # or caps lock, but nothing tells it
    key = "["+(letter or (code+end if end in "u~" else end))
    if event == "3": return self.pressed.pop(key, None)
    if self.exact and key == "[99u" and modifiers & 4 and event != "2": pthread_kill(main_thread().ident, SIGINT)
    release = inf if self.exact and (text != "94" or modifiers & 1) else monotonic()+config.RELEASE  # foot forgets to release a dead ^
    if not self.exact:
      if modifiers & 1: self.pressed["shift"] = "shift", release
      if modifiers & 4: self.pressed["ctrl"] = "ctrl", release
    if modifiers & 65 == 64 and chr(int(base or 0)).isdecimal(): text = base  # caps lock gives the digits of AZERTY
    name = chr(int(text or code)) if end == "u" else "\0"
    self.pressed[key] = name if name.isprintable() else key, release
