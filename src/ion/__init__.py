"""This is just a little low level library for fetching keyboard input.
This is a porting of the Numworks module, and add other methods created by others OS (like Omega or Upsilon).
"""
from .internal import config as _config, keys as _keys
from .internal.ion import ion as _ion

__version__ = "3.0.0"
# Put all keys in __all__ and define each key only by its code
__all__ = ["KEY_"+_key for _key, *_ in _keys.KEYS]
globals().update(("KEY_"+_key, _code) for _key, _code, *_ in _keys.KEYS)  # TODO: it's a good way to do that?


### Methods
# Numworks
@_ion.event
def keydown(k, /): """Return True if the k key is pressed (not release)"""


# Omega and Upsilon
if _config.OS_MODE != 1:
  __all__ += ["file"]  # idk what is this

  class file:  # I don't know why this exist, but is in source code of Omega and Upsilon
    SEEK_SET, SEEK_CUR, SEEK_END = 0, 1, 2
    def __init__(self, *_, **__):
      raise TypeError("cannot create 'file' instances")


# Upsilon
if _config.OS_MODE in (0, 3):
  @_ion.event
  def get_keys(): """Get name of pressed keys"""

  # All the following functions only give a fake result to give a real look of library
  @_ion.event
  def battery(): """Return battery voltage"""
  @_ion.event
  def battery_level(): """Return battery level"""
  @_ion.event
  def battery_ischarging(): """Return True if the battery is charging"""
  @_ion.event
  def set_brightness(level, /): """Set brightness level of screen"""
  @_ion.event
  def get_brightness(): """Get brightness level of screen"""
