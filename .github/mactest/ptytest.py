"""ptytest.py : drive ion inside a pseudo terminal that plays a kitty (exact) or a VTE (plain) terminal"""
import os, pty, sys, time, termios, select, signal, re
PY = sys.argv[1]; env = {k: v for k, v in os.environ.items() if k not in ("DISPLAY", "WAYLAND_DISPLAY")} | {"TERM": "xterm-256color", "ION_DISABLE_WARNINGS": ""}
from ctypes import CDLL, c_char_p; ptsname = CDLL(None).ptsname; ptsname.restype = c_char_p
class Term:
  def __init__(self, *args, exact=True):
    self.pid, self.fd = pty.fork()
    if not self.pid: os.execve(PY, [PY, *args], env)
    self.out, self.exact = b"", exact; self.before = termios.tcgetattr(self.fd)
  def read(self, t=.3):
    end = time.time()+t
    while (left := end-time.time()) > 0:
      if select.select([self.fd], [], [], left)[0]:
        try: d = os.read(self.fd, 4096)
        except OSError: break
        self.out += d
        if b"\x1b[?u" in d: time.sleep(.02); os.write(self.fd, (b"\x1b[?0u" if self.exact else b"")+b"\x1b[?62;22c")
    return self.out
  def wait(self, what, t=5):
    end = time.time()+t
    while what not in self.out and time.time() < end: self.read(.05)
    return what in self.out
  def send(self, s): os.write(self.fd, s.encode())
  def local(self): a = termios.tcgetattr(self.fd); return bool(a[3] & termios.ECHO), bool(a[3] & termios.ICANON)
  def end(self, t=3):
    end = time.time()+t
    while time.time() < end:
      self.read(.05); p, st = os.waitpid(self.pid, os.WNOHANG)
      if p: return os.waitstatus_to_exitcode(st)
    os.kill(self.pid, 9); os.waitpid(self.pid, 0); return "stuck"
def check(name, ok, info=""): print("  ok " if ok else "FAIL ", name, info if not ok else "")
for exact in (True, False):
  print("exact terminal" if exact else "plain terminal")
  t = Term("-c", "import ion, time\nion.keydown(0); print('go', flush=True)\nwhile True: time.sleep(.01)", exact=exact); t.wait(b"go"); t.read(.2)
  check("no echo while reading", t.local() == (False, False), t.local()); t.send("\x1b[99;5u" if exact else "\x03"); r = t.end()
  check("ctrl+c without any keydown()", r in (130, -2) and b"KeyboardInterrupt" in t.out, (r, t.out[-200:])); check("protocol stopped", not exact or t.out.rfind(b"\x1b[<u") > t.out.rfind(b"\x1b[>30u") > 0)
  t = Term("-c", "import ion, time\nion.keydown(0); time.sleep(.3); print('go', ion.keydown(ion.KEY_OK), flush=True)\nx = input('name? '); print('got', repr(x), flush=True)\nion.keydown(0); print('again', flush=True); time.sleep(.6); print(sorted(ion._ion.held()), flush=True)", exact=exact)
  t.read(.2); t.send("\x1b[13;1:1u" if exact else "\r"); t.wait(b"go"); t.wait(b"name?"); t.read(.15); check("cooked in input()", t.local() == (True, True), t.local()); n = len(t.out)
  t.send("zeta\n"); check("input() returns the line", t.wait(b"got 'zeta'"), t.out[-200:]); check("typed line echoed", b"zeta" in t.out[n:]); t.wait(b"again"); t.read(.15); check("reads again after input()", t.local() == (False, False), t.local())
  t.send("\x1b[1;1:1D" if exact else "\x1b[D"); 
  if not exact: time.sleep(.38); t.send("\x1b[D")
  r = t.end(); check("key read again", b"[0]" in t.out, t.out[-120:]); check("exit code", r == 0, r)
  try: a = termios.tcgetattr(t.fd); check("terminal restored at the end", a == t.before, (a, t.before))
  except termios.error: print("  (closed)")
  for how, code, want in (("exit", "import sys; sys.exit(3)", 3), ("raise", "1/0", 1)):
    t = Term("-c", f"import ion\nion.keydown(0)\n{code}", exact=exact); r = t.end(); check(how, r == want and (b"\x1b[<u" in t.out) == exact, (r, t.out[-200:]))
  t = Term("-q", "-i", "-c", "import ion; ion.keydown(0)", exact=exact); t.read(.9); n = len(t.out); t.send("6*7\r"); ok = t.wait(b"42"); check("interactive prompt", ok, t.out[n:][-300:])
  t.read(.2); t.send("ion.keydown(0)\r"); t.read(.5); n = len(t.out); t.send("print('a'+'b')\r"); check("prompt after another keydown()", t.wait(b"ab"), t.out[n:][-300:])
  t.read(.2); t.send("input('q? ')\r"); t.read(.4); t.send("yes\r"); check("input() at the prompt", t.wait(b"'yes'"), t.out[-300:]); t.send("exit()\r"); r = t.end(); check("exit()", r == 0, r)
  if exact:
    t = Term("-c", "import ion, time\nion.keydown(0); print('go', flush=True); time.sleep(.3)\nfor i in range(3): print(sorted(ion._ion.held()), flush=True); time.sleep(.3)", exact=True); t.wait(b"go"); t.read(.1); t.send("\x1b[1;1:1D"); t.wait(b"[0]"); t.send("\x1b[O"); r = t.end(); check("released when the focus is lost", b"[]" in t.out, t.out[-100:])
  for sig in (signal.SIGKILL, signal.SIGTERM):
    t = Term("-c", "import ion, time\nion.keydown(0); print('go', flush=True); time.sleep(9)", exact=exact); t.wait(b"go"); t.read(.2); n = len(t.out)
    hold = os.open(ptsname(t.fd).decode(), os.O_RDWR | os.O_NOCTTY); os.kill(t.pid, sig); os.waitpid(t.pid, 0); t.read(.3)
    check(f"killed by {sig.name}: terminal restored", t.local() == (True, True) and (b"\x1b[<u" in t.out[n:]) == exact, (t.local(), t.out[n:])); os.close(hold)
