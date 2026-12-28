"""The heart of the emulator: it opens the window and fires the functions of kandinsky, which last as long as on the calculator."""
######### Imports #########
import sys
from functools import wraps
from math import sqrt
from threading import Thread
from time import perf_counter, sleep

from . import colors, config, draw, tests

if sys.platform == "darwin": from .mac import patcher as gui
else: from . import gui


######### Main code #########
class Core(Thread):
  window, error, debt = gui.Window, "unable to open the window", 0

  def __init__(self):
    """Open the window and wait for it."""
    super().__init__(name="KandinskyCore")
    draw.rect(0, 0, config.WIDTH, config.HEIGHT, colors.convert("white"))
    self.start()
    while self.is_alive() and not self.window.frames: sleep(.001)  # Wait a little to synchronize it
    if not self.window.frames: raise RuntimeError(self.error)
    # Hide the error of a ctrl+c in the terminal, while python waits for the window at the end of the script
    sys.unraisablehook = lambda error, show=sys.unraisablehook: error.exc_type is KeyboardInterrupt or show(error)

  def run(self):
    try:
      self.window = gui.Window()
      self.window.loop()
    except Exception as e: self.error = e
    self.window.opened = False

  def event(self, prototype):
    """Decorator: add the prototype to __all__, check the arguments with it, then fire the method of the same name."""
    method, verify = getattr(self, prototype.__name__), self.verify
    public = prototype.__globals__["__all__"]
    if prototype.__name__ not in public: public.append(prototype.__name__)
    @wraps(prototype)
    def fire(*args, **kwargs):
      if config.DEBUG: print(f"DEBUG: {prototype.__name__}{args}")
      try:
        prototype(*args, **kwargs)
        verify()
        return method(*args)
      except BaseException as e: raise e if config.DEBUG else e.with_traceback(None)
    return fire

  def verify(self):
    """Wait while the emulator is paused, stop the script if the window has been closed."""
    while self.window.paused and self.window.opened: sleep(.01)
    if not self.window.opened: raise KeyboardInterrupt("RuntimeError: kandinsky window destroyed")

  def sleep(self, delay_us):
    """Too short to be slept one by one, the delays are paid off together, with what the last sleep got wrong."""
    self.debt += delay_us*self.window.ratio/1e6
    self.window.dirty = True
    if self.debt > .004:
      begin = perf_counter()
      sleep(self.debt)
      self.debt -= perf_counter()-begin

### methods
  def get_pixel(self, x, y):
    tests.int(x, y)
    self.sleep(77)
    return colors.unpack(colors.pack(draw.screen[y*config.WIDTH+x])) if 0 <= x < config.WIDTH and 0 <= y < config.HEIGHT else (0, 0, 0)

  def set_pixel(self, x, y, color):
    tests.int(x, y)
    draw.pixel(x, y, colors.convert(color))
    self.sleep(96)

  def color(self, r, g=None, b=None):
    if (g is None) != (b is None): raise TypeError("color takes 1 or 3 arguments")
    self.sleep(100)
    return colors.unpack(colors.convert(r if g is None else (r, g, b)))

  def draw_string(self, text, x, y, color=(0, 0, 0), background=(248, 252, 248), font=False, italic=False):  # TODO: italic fonts
    tests.str(text)
    tests.int(x, y)
    draw.text(draw.SMALL if font else draw.LARGE, text, x, y, colors.convert(color), colors.convert(background))
    self.sleep(86*len(text))

  def fill_rect(self, x, y, width, height, color):
    tests.int(x, y, width, height)
    if width < 0: x, width = x+width, -width
    if height < 0: y, height = y+height, -height
    draw.rect(x, y, width, height, colors.convert(color))
    self.sleep(130+.07*min(width, config.WIDTH)*min(height, config.HEIGHT))

  def quit(self):
    self.window.close()

  def draw_line(self, x1, y1, x2, y2, color):
    tests.int(x1, y1, x2, y2)
    draw.line(x1, y1, x2, y2, colors.convert(color))
    self.sleep(1)

  def wait_vblank(self):
    """why this?"""
    frame = self.window.frames
    while self.window.frames == frame and self.window.opened: sleep(.001)

  def get_keys(self):
    """Don't tell me about this XD, it's omega"""
    # We need to import ion here, to not import it if this method isn't called
    # Use the internal API because method doesn't exist with OS_MODE=2
    try: from ion.internal.ion import ion
    # Raise an error if Ion-Numworks is not installed, is outdated, or if another module is called ion
    except ImportError: raise NotImplementedError("please install or upgrade 'ion-numworks' before using this method") from None
    return ion.get_keys()

  def draw_circle(self, x, y, r, color):
    tests.int(x, y, r)
    r = abs(r)
    draw.circle(x, y, r, colors.convert(color))
    self.sleep(max(0, r*(sqrt(1000)-sqrt(r))))

  def fill_circle(self, x, y, r, color):
    tests.int(x, y, r)
    r = abs(r)
    draw.disc(x, y, r, colors.convert(color))
    self.sleep(sqrt(r)*(r+sqrt(1000*r)-10))

  def fill_polygon(self, points, color):
    tests.list(points)
    if len(points) < 3: raise ValueError("polygon must have at least 3 points")
    for point in points:
      tests.list(point)
      if len(point) != 2: raise ValueError(f"requested length 2 but object has length {len(point)}")
      tests.int(*point)
    draw.polygon(points, colors.convert(color))
    self.sleep(len(points))

  def get_palette(self):
    return {"Toolbar":        colors.unpack(colors.pack(config.OS[self.window.os][2])),
            "AccentText":     (0, 132, 120),
            "HomeBackground": (248, 252, 248),
            "PrimaryText":    (0, 0, 0),
            "SecondaryText":  (104, 108, 104)}
###


core = Core()
