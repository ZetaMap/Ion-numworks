from common import *
HERE = os.path.dirname(os.path.abspath(__file__)); LOG = "/tmp/term.log"
if len(sys.argv) > 1 or "INSIDE" in os.environ:  # in the terminal or IDE
  os.environ["ION_OS_MODE"] = "0"; f = open(LOG, "w", buffering=1); sys.stdout = f
  import ion, warnings
  t = time.time(); ion.keydown(0); print(f"first keydown: {time.time()-t:.2f}s"); b = sys.modules["ion.internal.backend"]; m = b.backends[0]
  print("backends", [type(x).__name__ for x in b.backends], "| listen:", Quartz.CGPreflightListenEventAccess())
  pid, chain = os.getpid(), []
  while pid: chain.append((pid, subprocess.run(["ps", "-o", "comm=", "-p", str(pid)], capture_output=True, text=True).stdout.strip().split("/")[-1])); pid = m.parent(pid)
  print("parents", chain, "\nconsole_pid", m.console_pid, "| in front", m.focus())
  t = time.time(); [m.window_pids() for _ in range(200)]; print(f"list of the windows: {(time.time()-t)*5:.2f} ms")
  t = time.time(); [ion.keydown(0) for _ in range(20000)]; print(f"keydown: {(time.time()-t)*50:.2f} us")
  last, end = None, time.time()+14
  while time.time() < end:
    if (s := (m.focus() == m.console_pid, sorted(m.read_keys()), sorted(ion.get_keys()))) != last: print(f"{time.time():.1f} terminal in front: {s[0]}, read: {s[1]}, given: {s[2]}"); last = s
    time.sleep(.01)
  print("end"); os._exit(0)
APP = os.environ.get("APP", "Terminal")
def click():
  w = next((w for w in Quartz.CGWindowListCopyWindowInfo(1, 0) if w["kCGWindowLayer"] == 0), None)
  if not w: return print("no window")
  b = w["kCGWindowBounds"]; print("click on", w["kCGWindowOwnerName"], w["kCGWindowOwnerPID"], flush=True)
  for kind in 5, 1, 2: Quartz.CGEventPost(0, Quartz.CGEventCreateMouseEvent(None, kind, (b["X"]+b["Width"]/2, b["Y"]+b["Height"]-20), 0)); time.sleep(.1)
if os.path.exists(LOG): os.remove(LOG)
if APP == "IDLE": subprocess.Popen([sys.executable, "-m", "idlelib", "-r", os.path.abspath(__file__)], env={**os.environ, "INSIDE": "1", "ION_DISABLE_WARNINGS": ""}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1.5); click()
else:
  c = "/tmp/t.command"; open(c, "w").write(f"#!/bin/bash\nexport ION_DISABLE_WARNINGS=\n{sys.executable} {HERE}/terminal.py in\n"); os.chmod(c, 0o755)
  try: subprocess.run(["open", "-a", APP, c], timeout=10)
  except subprocess.TimeoutExpired: print("open is stuck")
  if "iTerm" in APP: time.sleep(5); picture("question"); post(36, True); post(36, False)
t = time.time()
while time.time()-t < 20 and not (os.path.exists(LOG) and "keydown:" in open(LOG).read()): time.sleep(.2)
time.sleep(1); picture("terminal"); print("keys in the terminal", f"{time.time():.1f}", flush=True)
for c in 126, 7: post(c, True); time.sleep(.4); post(c, False); time.sleep(.3)
subprocess.run(["open", "-a", "TextEdit"], timeout=10); time.sleep(2.5); print("keys in TextEdit", f"{time.time():.1f}", front()[:4], flush=True)
for c in 126, 7: post(c, True); time.sleep(.4); post(c, False); time.sleep(.3)
picture("textedit"); time.sleep(6); print(open(LOG).read() if os.path.exists(LOG) else "no log")
