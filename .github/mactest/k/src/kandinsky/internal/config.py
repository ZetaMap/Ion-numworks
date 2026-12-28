"""Options of the emulator, read from the environment on import."""
from os import environ

OS = (  # name, drawing time ratio, header color, angle unit, has a clock, battery
  ("PC",       0,  0x4a4a4a, "deg",     False, "battery1.png"),
  ("Numworks", 1,  0xffb531, "deg",     False, "battery0.png"),
  ("Omega",    .8, 0xc53431, "sym/deg", True,  "battery0.png"),
  ("Upsilon",  .9, 0x7ea2ce, "sym/deg", True,  "battery1.png"),
)
MODELS = ("n0100", 0), ("n0110", 1), ("n0120", 0)  # name, drawing time ratio (0: not available yet)
ZOOMS = range(1, 5)


######### Environ config #########
def option(name, values, default=1):
  value = environ.get("KANDINSKY_"+name, "")
  return int(value) if value.isdecimal() and int(value) in values else default

# '0': PC, '1': Numworks, '2': Omega, '3': Upsilon
OS_MODE = option("OS_MODE", range(len(OS)))
# '0': n0100, '1': n0110, '2': n0120
MODEL = option("MODEL_MODE", range(len(MODELS)))
ZOOM = option("ZOOM_RATIO", ZOOMS)
DEBUG = "KANDINSKY_ENABLE_DEBUG" in environ
NO_GUI = "KANDINSKY_NO_GUI" in environ

HEAD, WIDTH, HEIGHT = 18, 320, 222
if "KANDINSKY_SCREEN_SIZE" in environ:
  w, _, h = environ["KANDINSKY_SCREEN_SIZE"].partition("x")
  if not (w.isdecimal() and h.isdecimal()): raise ValueError("invalid screen format. format to use: '<width>x<height>'")
  if int(w) < WIDTH or int(h) < HEAD+HEIGHT: raise ValueError(f"screen dimensions must be at least {WIDTH}x{HEAD+HEIGHT}")
  WIDTH, HEIGHT = int(w), int(h)-HEAD
TOTAL = HEAD+HEIGHT
