"""A game started from Terminal: kandinsky and ion together, without any click"""
from common import *
L = "/tmp/both.log"
if len(sys.argv) > 1:
  sys.stdout = open(L, "w", buffering=1); os.environ["ION_OS_MODE"] = "0"; t = time.time(); import kandinsky as k, ion; from kandinsky.internal.core import core
  k.draw_string("game", 10, 10); print("child", core.window.process.pid, f"after {time.time()-t:.2f}s"); time.sleep(1.5); until_seen(ion); press_all(ion); print("end"); os._exit(0)
open("/tmp/b.command", "w").write(f"#!/bin/bash\n{sys.executable} {os.path.abspath(__file__)} in\n"); os.chmod("/tmp/b.command", 0o755); subprocess.run(["open", "-a", "Terminal", "/tmp/b.command"]); t = time.time()
while time.time()-t < 60 and not (os.path.exists(L) and "end" in open(L).read()): time.sleep(.3)
picture("both"); print(open(L).read() if os.path.exists(L) else "no log")
