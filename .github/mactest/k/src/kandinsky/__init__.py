"""A small module allowing to link the kandinsky module, from the Numworks, to a window.
Useful if you want to test your program without putting it on the calculator.
In addition, this module also emulates the drawing speed, and has many other features.
See https://github.com/ZetaMap/Kandinsky-Numworks for more information.
"""
from .internal import config as _config
from .internal.core import core as _core

__version__ = "3.0.0"
__all__ = []


# Numworks basic methods
@_core.event
def get_pixel(x, y, /): """Return pixel (x, y) color"""
@_core.event
def set_pixel(x, y, color, /): """Color pixel (x, y)"""
@_core.event
def color(r, g=None, b=None, /): """Define a rgb color"""
@_core.event
def fill_rect(x, y, width, height, color, /): """Fill a rectangle at pixel (x, y)"""

if _config.OS_MODE == 1:
  @_core.event
  def draw_string(text, x, y, color=(0, 0, 0), background=(248, 252, 248), /): """Display a text from pixel (x, y)"""


# New method of kandinsky, only on PC
@_core.event
def quit(): """Close manually the window without notifying the user"""


# The next methods are added according to OS
# In pc mode, all of them are added

# Omega methods, also in Upsilon
if _config.OS_MODE != 1:
  # Some fields of omega, define size of font for python
  __all__ += ["small_font", "large_font"]
  small_font, large_font = _config.OS_MODE != 2, _config.OS_MODE == 2  # swapped on Omega

  # Argument added by Omega
  @_core.event
  def draw_string(text, x, y, color=(0, 0, 0), background=(248, 252, 248), font=False, /): """Display a text from pixel (x, y)"""
  @_core.event
  def draw_line(x1, y1, x2, y2, color, /): """Draw a line at (x1, y1) to (x2, y2)"""
  @_core.event
  def wait_vblank(): """Wait for screen refresh"""


# Upsilon moved this method and epsilon don't have this
if _config.OS_MODE in (0, 2):
  @_core.event
  def get_keys(): """Get name of pressed keys"""


# Upsilon methods
if _config.OS_MODE in (0, 3):
  @_core.event
  def draw_string(text, x, y, color=(0, 0, 0), background=(248, 252, 248), font=False, italic=False, /): """Display a text from pixel (x, y)"""
  @_core.event
  def draw_circle(x, y, r, color, /): """Draw circle at (x, y) of radius r"""
  @_core.event
  def fill_circle(x, y, r, color, /): """Fill circle at (x, y) of radius r"""
  @_core.event
  def fill_polygon(points, color, /): """Fill polygon at points [(x1, y1), ...]"""
  @_core.event
  def get_palette(): """Get theme palette"""
