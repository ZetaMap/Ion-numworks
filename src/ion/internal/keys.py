"""The keys of the calculator, and the ones of the computer that replace them."""
import sys

# NOTE: the 'code' means the Numworks keyboard keycode, not a real keyboard keycode
KEYS = (  # constant, code, name given by get_keys(), keys of the computer: the character they type, or their names (kp_ for the numpad)
  ("LEFT", 0, "left", "left kp_left"),         ("UP", 1, "up", "up kp_up"),
  ("DOWN", 2, "down", "down kp_down"),         ("RIGHT", 3, "right", "right kp_right"),
  ("OK", 4, "OK", "return enter kp_enter"),    ("BACK", 5, "back", "delete kp_delete"),
  ("HOME", 6, "home", "escape esc"),           ("ONOFF", 7, "onOff", "end kp_end"),
  ("SHIFT", 12, "shift", "shift shift_l shift_r"),
  ("ALPHA", 13, "alpha", "ctrl ctrl_l ctrl_r control_l control_r"),  # normalize the modifier. E.g. ctrl_r -> ctrl
  ("XNT", 14, "xnt", "x"),                 ("VAR", 15, "var", "v"),
  ("TOOLBOX", 16, "toolbox", '"'),         ("BACKSPACE", 17, "backspace", "backspace"),
  ("EXP", 18, "exp", "e"),                 ("LN", 19, "ln", "n"),
  ("LOG", 20, "log", "l"),                 ("IMAGINARY", 21, "imaginary", "i"),
  ("COMMA", 22, "comma", ","),             ("POWER", 23, "power", "^ dead_circumflex"),
  ("SINE", 24, "sin", "s"),                ("COSINE", 25, "cos", "c"),
  ("TANGENT", 26, "tan", "t"),             ("PI", 27, "pi", "p"),
  ("SQRT", 28, "sqrt", "r"),               ("SQUARE", 29, "square", ">"),
  ("SEVEN", 30, "7", "7"),                 ("EIGHT", 31, "8", "8"),
  ("NINE", 32, "9", "9"),                  ("LEFTPARENTHESIS", 33, "(", "("),
  ("RIGHTPARENTHESIS", 34, ")", ")"),      ("FOUR", 36, "4", "4"),
  ("FIVE", 37, "5", "5"),                  ("SIX", 38, "6", "6"),
  ("MULTIPLICATION", 39, "*", "*"),        ("DIVISION", 40, "/", "/"),
  ("ONE", 42, "1", "1"),                   ("TWO", 43, "2", "2"),
  ("THREE", 44, "3", "3"),                 ("PLUS", 45, "+", "+"),
  ("MINUS", 46, "-", "-"),                 ("ZERO", 48, "0", "0"),
  ("DOT", 49, ".", "."),                   ("EE", 50, "EE", "!"),
  ("ANS", 51, "Ans", "a"),                 ("EXE", 52, "EXE", "insert kp_insert"),
)
NAMES = {code: name for _, code, name, _ in KEYS}
CODES = {key: code for _, code, _, keys in KEYS for key in keys.split()}


def codes(names):
  """Codes of the keys of the calculator, from the names of the keys of the computer"""
  # We `.lower()` it, so that holding shift or having caplock enabled does not disable letter-binded keys.
  found = {CODES[name] for name in map(str.lower, names) if name in CODES}
  # Insert doesn't exists on mac keyboards, so use shift+enter
  if sys.platform == "darwin" and found >= (both := {CODES["shift"], CODES["enter"]}): found = found - both | {CODES["insert"]}
  return found
