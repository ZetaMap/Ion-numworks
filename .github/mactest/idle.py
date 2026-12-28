"""A script started from IDLE: ion opens the kandinsky window to type the keys"""
from common import *
L = "/tmp/idle.log"
if "INSIDE" in os.environ:
  os.environ["ION_OS_MODE"] = "0"; out = open(L, "w", buffering=1)
  import ion, warnings; warnings.showwarning = lambda m, *a: out.write(f"warning: {m}\n")
  ion.keydown(0); out.write(f"ready, kandinsky: {'kandinsky' in sys.modules}, backends: {[type(b).__name__ for b in sys.modules['ion.internal.backend'].backends]}\n"); last, end = None, time.time()+9
  while time.time() < end:
    if (s := sorted(ion.get_keys())) != last: out.write(f"{s}\n"); last = s
    time.sleep(.01)
  out.write("end\n"); os._exit(0)
subprocess.Popen([sys.executable, "-m", "idlelib", "-r", os.path.abspath(__file__)], env={**os.environ, "INSIDE": "1"}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); t = time.time()
while time.time()-t < 25 and not (os.path.exists(L) and "ready" in open(L).read()): time.sleep(.2)
time.sleep(2); picture("idle")
for k in 126, 7, 56, 18: post(k, True); time.sleep(.3); post(k, False)
time.sleep(6); print(open(L).read() if os.path.exists(L) else "no log"); subprocess.run(["pkill", "-f", "idlelib"])
