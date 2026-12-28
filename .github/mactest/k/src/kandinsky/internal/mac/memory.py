"""The memory shared between the script and the other python, which has it as its output."""
from ctypes import Structure, c_bool, c_char, c_double, c_uint32, sizeof
from mmap import mmap
from tempfile import TemporaryFile

from .. import draw

class State(Structure):
  _fields_ = [("ratio", c_double), ("frames", c_uint32), ("os", c_uint32), ("opened", c_bool), ("paused", c_bool), ("dirty", c_bool), ("ended", c_bool),
              ("keys", c_char*1000)]  # names of the keys held down, or why the window can't open

SIZE = draw.screen.nbytes
file = None if __package__ == "window.mac" else TemporaryFile()
if file: file.truncate(SIZE+sizeof(State))
memory = mmap(file.fileno() if file else 1, SIZE+sizeof(State))
state, screen = State.from_buffer(memory, SIZE), memoryview(memory)[:SIZE].cast("I")
