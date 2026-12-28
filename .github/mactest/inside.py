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
def cost(name, f, n=300): t = time.time(); [f() for _ in range(n)]; say(f"{name}: {(time.time()-t)*1e6/n:.1f} us")
m = create_string_buffer(16); cost("KeyState", lambda: cg.CGEventSourceKeyState(0, 126)); cost("GetKeys", lambda: carbon.GetKeys(m)); cost("FlagsState", lambda: cg.CGEventSourceFlagsState(0))
last, end, seen = None, time.time()+T, set()
while time.time() < end and not os.path.exists("/tmp/next"):
  carbon.GetKeys(m); k = int.from_bytes(m.raw, "little"); seen |= {c for c in range(128) if k>>c & 1}; time.sleep(.005)
say("SEEN", *sorted(seen))
say("PROBED"); os.environ["ION_OS_MODE"] = "0"
import termios, tty; termios.tcflush(0, termios.TCIFLUSH)
t = time.time(); import ion; ion.keydown(0); b = sys.modules["ion.internal.backend"].backends; mac = b[0]; say("console", mac.console_pid, "front", mac.focus(), "parent", os.getppid()); cost("read_keys", mac.read_keys); cost("focus", mac.focus); cost("keydown", lambda: ion.keydown(0), 5000); say(f"ion ready in {time.time()-t:.2f}s", [type(x).__name__ for x in b], "exact:", getattr(b[-1], "exact", "?") if b else "?", "pynput" in sys.modules)
last, end = None, time.time()+100
while time.time() < end and not os.path.exists("/tmp/stop"):
  if (s := sorted(ion.get_keys())) != last: say("ION", *s); last = s
  time.sleep(.005)
say("END"); os._exit(0)
