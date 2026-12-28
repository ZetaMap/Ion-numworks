"""Send keys to a real terminal application, and read what the script inside has seen"""
from common import *
from ion.internal.keys import KEYS as TABLE
APP, L, T = sys.argv[1], "/tmp/inside.log", 60; HERE = os.path.dirname(os.path.abspath(__file__)); NAMES = {n: name for n, _, name, _ in TABLE}
def log(): return open(L).read() if os.path.exists(L) else ""
def wait(what, t):
  end = time.time()+t
  while time.time() < end and what not in log(): time.sleep(.1)
  return what in log()
for f in L, "/tmp/stop", "/tmp/next": os.path.exists(f) and os.remove(f)
c = "/tmp/i.command"; open(c, "w").write(f"#!/bin/bash\n{sys.executable} {HERE}/inside.py {T}\n"); os.chmod(c, 0o755); subprocess.run(["open", "-a", APP, c], timeout=10)
if "iTerm" in APP: time.sleep(5); post(36, True); post(36, False)
print(APP, "started:", wait("program", 15)); time.sleep(1)
ALL = sorted({*KEYS.values(), *SHIFTED.values(), 48, 49, 57, 60, 62, 55, 58, 76, 65, 67, 69, 75, 78, 82, 83, 92, 114, 115, 116, 121, 122, 96})
for k in ALL: post(k, True); time.sleep(.02); post(k, False)
open("/tmp/next", "w"); print("sent:", *ALL)
wait("ion ready", 20); time.sleep(1); print(log(), flush=True)
bad = []
def one(name, code, shifted):
  for _ in range(2):
    n = len(log())
    if shifted: post(56, True)
    post(code, True, 0x20002 if shifted else 0); time.sleep(.1); post(code, False, 0x20002 if shifted else 0)
    if shifted: post(56, False)
    time.sleep(.2); seen = [l.split()[2:] for l in log()[n:].splitlines() if " ION" in l]
    if any(NAMES[name] in s for s in seen): return
  bad.append((name, seen))
for n, k in KEYS.items(): one(n, k, False)
for n, k in SHIFTED.items(): one(n, k, True)
print(f"{46-len(bad)}/46 keys ok", *bad, sep="\n  "); picture("app"+os.path.basename(APP).split(".")[0])
n = len(log()); post(7, True); time.sleep(.4)
for _ in range(12):
  e = Quartz.CGEventCreateKeyboardEvent(None, 7, True); Quartz.CGEventSetIntegerValueField(e, Quartz.kCGKeyboardEventAutorepeat, 1); Quartz.CGEventPost(Quartz.kCGHIDEventTap, e); time.sleep(.08)
post(7, False); time.sleep(.4); print("x held for 1.4s:", *[l for l in log()[n:].splitlines()], sep="\n  ")
n = len(log()); post(126, True); time.sleep(1.2); post(126, False); time.sleep(.4); print("up held for 1.3s, without any repetition:", *[l for l in log()[n:].splitlines()], sep="\n  ")
subprocess.run(["open", "-a", "TextEdit"], timeout=10); time.sleep(2); n = len(log())
for k in 126, 7, 56: post(k, True); time.sleep(.4); post(k, False)
print("typed in TextEdit, seen by ion:", log()[n:].splitlines())
open("/tmp/stop", "w"); wait("END", 5); print(log()[-60:])
