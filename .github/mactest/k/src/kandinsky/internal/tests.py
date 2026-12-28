"""Checks of the types, with the errors of the calculator."""

def create(message, *types, derived=False):
  """
  Decorator to create the test. Put this before a function with (value) argument, empty or which checks the value further.

  The message can contains {found} key to format found type. With derived=True, the derived types are also valid.
  """
  def decorator(check):
    def test(*values):
      for v in values:
        if type(v) not in types and not (derived and isinstance(v, types)): raise TypeError(message.format(found=type(v).__name__))
        check(v)
    return test
  return decorator


@create("can't convert {found} to float", int, float, bool)
def float(value): ...

@create("can't convert {found} to int", int, derived=True)
def int(value):
  if not -1<<31 <= value < 1<<31: raise OverflowError("overflow converting long int to machine word")

@create("can't convert {found!r} object to str implicitly", str)
def str(value): ...

@create("object {found!r} isn't a tuple or list", tuple, list)
def list(value): ...
