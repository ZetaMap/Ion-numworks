from . import quit

try: from . import demo
except ModuleNotFoundError as e:
  if e.name != "ion": raise
  quit()
  raise SystemExit("ion module isn't installed, type 'pip install kandinsky[ion]' to install it") from None
