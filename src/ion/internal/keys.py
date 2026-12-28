"""The keys of the calculator."""

# NOTE: the 'code' means the Numworks keyboard keycode, not a real keyboard keycode
# The keys of the computer are the character they type, their names, or the codes given by the terminals ([), by Windows (#) and by macOS (@)
KEYS = (  # constant, code, name given by get_keys(), keys of the computer
  ("LEFT", 0, "left", "left [d [57417u #37 @123"),                  ("UP", 1, "up", "up [a [57419u #38 @126"),
  ("DOWN", 2, "down", "down [b [57420u #40 @125"),                  ("RIGHT", 3, "right", "right [c [57418u #39 @124"),
  ("OK", 4, "OK", "return enter [13u [10u [57414u #13 @36 @76"),    ("BACK", 5, "back", "delete [3~ [57426u #46 @117"),
  ("HOME", 6, "home", "escape esc [27u #27 @53"),                   ("ONOFF", 7, "onOff", "end [f [4~ [8~ [57424u #35 @119"),
  ("SHIFT", 12, "shift", "shift shift_l shift_r [57441u [57447u #16 @56 @60"),
  ("ALPHA", 13, "alpha", "ctrl ctrl_l ctrl_r control_l control_r [57442u [57448u #17 @59 @62"),  # normalize the modifier. E.g. ctrl_r -> ctrl
  ("XNT", 14, "xnt", "x"),                 ("VAR", 15, "var", "v"),
  ("TOOLBOX", 16, "toolbox", '"'),         ("BACKSPACE", 17, "backspace", "backspace [127u [8u #8 @51"),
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
  ("ANS", 51, "Ans", "a"),                 ("EXE", 52, "EXE", "insert [2~ [57425u #45"),
)
NAMES = {code: name for _, code, name, _ in KEYS}
CODES = {key: code for _, code, _, keys in KEYS for key in keys.split()}
