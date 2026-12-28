"""Options of the library, read from the environment on import."""
from os import environ

######### Environ config #########
# '0': PC, '1': Numworks, '2': Omega, '3': Upsilon
OS_MODE = environ.get("ION_OS_MODE") or environ.get("KANDINSKY_OS_MODE")
OS_MODE = int(OS_MODE) if OS_MODE in ("0", "1", "2", "3") else 1
# Enable debug
DEBUG = "ION_ENABLE_DEBUG" in environ
# Disable warnings
WARNINGS = "ION_DISABLE_WARNINGS" not in environ
# Option to get input everywhere on system
EVERYWHERE = "ION_ENABLE_GET_INPUT_EVERYWHERE" in environ
# By default it just read kandinsky window (only if is focused)
CONSOLE = EVERYWHERE or "ION_DISABLE_KANDINSKY_INPUT_ONLY" in environ


######### Delays, in seconds #########
REFRESH = .005  # before asking the system again for the keys held down, because it takes time to answer
RELEASE = .12  # after which a key is released, when the terminal only repeats its character
