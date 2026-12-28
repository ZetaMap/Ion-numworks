"""The window of the emulator: its keyboard, its header and its refresh."""
from datetime import datetime
from sys import platform
from threading import main_thread
from time import monotonic

from . import menus
from .. import config, draw

CAPS, CTRL = 2, 4


class Window(menus.Menus):
  keys, ratio, frames, opened, dirty = {}, 0, 0, False, False  # read by the script, even before the opening and after the end

  def __init__(self):
    self.keys, self.opened, self.clock, self.due, self.asked = {}, True, "", 0, False
    self.open("Kandinsky Emulator", str(draw.DATA/"app.png"))
    self.batteries = [self.load(str(draw.DATA/battery)) for *_, battery in config.OS]
    self.add_menus()
    self.resize(self.zoom, self.resizable)  # Force set zoom of window
    self.tick()  # Set default data and refresh window

  def press(self, code, name, modifiers):
    if platform == "linux" and modifiers&3 == CAPS and 10 <= code < 20: name = str((code-9)%10)  # caps lock gives the digits of AZERTY, like on Windows
    if modifiers & CTRL and (action := self.shortcuts.get(name.lower())): action()
    else: self.hold(code, name)

  def hold(self, code, name=""):
    """Tell the script that a key is pressed or, without name, released."""
    if name: self.keys[code] = name
    else: self.keys.pop(code, None)

  def release_all(self, *_):
    self.keys.clear()

  def header(self):
    _, ratio, color, unit, clock, _ = config.OS[self.os]
    self.ratio, self.dirty = ratio*config.MODELS[self.model][1], True
    draw.rect(0, 0, config.WIDTH, config.HEAD, color, draw.head)
    draw.string(draw.SMALL, unit, 5, 2, 0xffffff, color, draw.head)
    draw.string(draw.SMALL, "PYTHON", config.WIDTH//2-21, 3, 0xffffff, color, draw.head)
    if clock: draw.string(draw.SMALL, self.clock, config.WIDTH-40, 3, 0xffffff, color, draw.head)
    draw.blit(self.batteries[self.os], config.WIDTH-(60 if clock else 20), 4, draw.head)

  def tick(self, *_):
    if not self.opened: return self.quit()
    self.due = max(self.due+1/60, now := monotonic())
    self.after(int(1000*(self.due-now)))
    if self.clock != (clock := f"{datetime.now():%H:%M}"):
      self.clock = clock
      self.header()
    if self.dirty:
      self.dirty = False
      self.show()
    self.frames += 1
    if not self.asked and self.ended():
      self.asked = True
      if self.ask("Script end", "Script finished!\nClose window?"): self.close()

  def ended(self):
    return not main_thread().is_alive()

  def close(self):
    self.opened = False  # Now all calls of kandinsky raise an error
