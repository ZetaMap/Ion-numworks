"""The heart of the library: the keys held down, read from the kandinsky window or, without it, from the console running the script."""
import sys
from functools import wraps
from random import uniform

from . import config, keys


class Ion:
  brightness = 240

  def event(self, prototype):
    """Decorator: add the prototype to __all__, check the arguments with it, then fire the method of the same name."""
    method = getattr(self, prototype.__name__)
    public = prototype.__globals__["__all__"]
    if prototype.__name__ not in public: public.append(prototype.__name__)
    @wraps(prototype)
    def fire(*args, **kwargs):
      try:
        prototype(*args, **kwargs)
        return method(*args)
      except BaseException as e: raise e if config.DEBUG else e.with_traceback(None)
    return fire

  def held(self):
    """Codes of the keys held down."""
    names, kandinsky = [], getattr(sys.modules.get("kandinsky.internal.core"), "core", None)  # since kandinsky 3
    if kandinsky:
      kandinsky.verify()
      names += kandinsky.window.keys.values()
    if config.CONSOLE or not kandinsky:
      from . import backend
      names += backend.pressed_keys()
    if config.DEBUG and names: print("DEBUG: held keys:", *names)
    # We `.lower()` it, so that holding shift or having caplock enabled does not disable letter-binded keys.
    codes = {keys.CODES[key] for key in (name.lower().replace("kp_", "") for name in names) if key in keys.CODES}
    if sys.platform == "darwin" and codes >= {4, 12}: codes = codes - {4, 12} | {52}  # Insert doesn't exists on mac keyboards, so use shift+enter
    return codes

### methods
  def keydown(self, k):
    if not isinstance(k, int): raise TypeError(f"can't convert {type(k).__name__} to int")
    return k in self.held()

  def get_keys(self):
    return {keys.NAMES[code] for code in self.held()}

  # All the following methods give a fake result, to have a real look of the library
  def battery(self):
    return uniform(4.209, 4.215)

  def battery_level(self):
    return 3

  def battery_ischarging(self):
    return True

  def set_brightness(self, level):
    if not isinstance(level, int): raise TypeError(f"can't convert {type(level).__name__} to int")
    self.brightness = min(level%256, 240)

  def get_brightness(self):
    return self.brightness


ion = Ion()
