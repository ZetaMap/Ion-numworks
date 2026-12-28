"""Colors of the calculator, as 0xRRGGBB.
https://github.com/numworks/epsilon/blob/master/shared/kandinsky/include/kandinsky/color.h
"""
from . import config, tests

NAMES = {
  "blue": 0x0000f8, "red": 0xf80000, "green": 0x50c000, "yellow": 0xf8fc00, "brown": 0x887050, "black": 0x000000,
  "white": 0xf8fcf8, "pink": 0xf8a8b0, "orange": 0xf88418, "purple": 0x682c78, "gray": 0xa0a4a0, "cyan": 0x00fcf8,
  "magenta": 0xf80488,
}
NAMES.update({name[0]: NAMES[name] for name in ("blue", "red", "green", "yellow", "white")}, k=0, grey=NAMES["gray"])


def pack(color):
  """Color shown by the RGB565 screen, expanded back to 8 bits per channel by Epsilon but not by Omega and Upsilon."""
  color &= 0xf8fcf8
  return color | color>>5 & 0x070007 | color>>6 & 0x000300 if config.OS_MODE < 2 else color

def unpack(color):
  return color>>16 & 255, color>>8 & 255, color & 255

def convert(color):
  if type(color) is str:
    if color in NAMES: color = NAMES[color]
    elif color.startswith("#"):
      if len(color) != 7: raise ValueError("RGB hex values are 6 bytes long")
      try: color = int(color[1:], 16)
      except ValueError: raise ValueError(f"invalid syntax for integer with base 16: '{color[1:]}'") from None
    else:
      try: gray = float(color)
      except ValueError: raise ValueError("invalid syntax for number") from None
      if not 0 <= gray <= 1: raise ValueError("Gray levels are between 0.0 and 1.0")
      color = int(255*gray)*0x010101
  elif type(color) is int: raise TypeError("Int are not colors")
  else:
    tests.list(color)
    if len(color) != 3: raise TypeError("Color needs 3 components")
    tests.float(*color)
    r, g, b = (int(c)&255 if 0 <= c < 1<<32 else 255*(c > 0) for c in color)
    color = r<<16 | g<<8 | b
  return pack(color)
