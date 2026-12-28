"""In the terminal, without any permission: what macOS tells about the keys, then what ion reads"""
import os, sys, time
from ctypes import CDLL, c_bool, c_int32, c_uint16, c_uint64, create_string_buffer
OUT = open("/tmp/inside.log", "w", buffering=1); T = float(sys.argv[1])
def say(*a): OUT.write(f"{time.time():.2f} "+" ".join(map(str, a))+"\n")
F = "/System/Library/Frameworks/"; cg = CDLL(F+"ApplicationServices.framework/ApplicationServices"); carbon = CDLL(F+"Carbon.framework/Carbon")
cg.CGEventSourceKeyState.argtypes, cg.CGEventSourceKeyState.restype = [c_int32, c_uint16], c_bool
cg.CGEventSourceFlagsState.argtypes, cg.CGEventSourceFlagsState.restype = [c_int32], c_uint64
cg.CGPreflightListenEventAccess.restype = cg.AXIsProcessTrusted.restype = c_bool
say("program", os.environ.get("TERM_PROGRAM"), "| listen:", cg.CGPreflightListenEventAccess(), "| trusted:", cg.AXIsProcessTrusted())
def state():
  m = create_string_buffer(16); carbon.GetKeys(m); m = int.from_bytes(m.raw, "little")
  return tuple(tuple(k for k in range(128) if cg.CGEventSourceKeyState(s, k)) for s in (0, 1)), tuple(k for k in range(128) if m>>k & 1), hex(cg.CGEventSourceFlagsState(0) & 0xff0000)
t = time.time(); [cg.CGEventSourceKeyState(0, 7) for _ in range(2000)]; say(f"KeyState takes {(time.time()-t)*500:.2f} us, FlagsState")
last, end = None, time.time()+T
while time.time() < end:
  if (s := state()) != last: say("session, hid:", s[0], "| GetKeys:", s[1], "| flags:", s[2]); last = s
  time.sleep(.01)
say("PROBED"); os.environ["ION_OS_MODE"] = "0"
import termios, tty; termios.tcflush(0, termios.TCIFLUSH)
t = time.time(); import ion; ion.keydown(0); b = sys.modules["ion.internal.backend"].backends; say(f"ion ready in {time.time()-t:.2f}s", [type(x).__name__ for x in b], "exact:", getattr(b[-1], "exact", "?") if b else "?", "pynput" in sys.modules)
last, end = None, time.time()+100
while time.time() < end and not os.path.exists("/tmp/stop"):
  if (s := sorted(ion.get_keys())) != last: say("ION", *s); last = s
  time.sleep(.005)
say("END"); os._exit(0)
