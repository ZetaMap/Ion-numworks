"""After the first key, does the window stop for a while? Same thing with a plain tkinter window"""
from common import *
if len(sys.argv) > 1:
  import tkinter; r = tkinter.Tk(); r.geometry("300x200"); r.after_idle(r.focus_force); t0 = float(sys.argv[1]); n = [0, time.time(), 0]
  def tick(): now = time.time(); n[2] = max(n[2], now-n[1]); n[1] = now; r.after(16, tick)
  def down(e): print(f"  {time.time()-t0:.2f}s {e.keysym}, longest stop {n[2]:.2f}s", flush=True); n[2] = 0
  r.bind("<KeyPress>", down); tick(); r.after(11000, r.destroy); r.mainloop(); sys.exit()
def keys(t0, seen=None):
  for i in range(18):
    post((7, 123, 126)[i%3], True); a = seen and seen(); post((7, 123, 126)[i%3], False); time.sleep(.15)
    if seen: print(f"  {time.time()-t0:.2f}s {a}", flush=True)
print("plain tkinter"); t0 = time.time(); p = subprocess.Popen([sys.executable, __file__, str(t0)]); time.sleep(3); print(f"  keys from {time.time()-t0:.2f}s", flush=True); keys(t0); p.wait(15)
print("kandinsky"); os.environ["ION_OS_MODE"] = "0"; import kandinsky as k, ion; from kandinsky.internal.core import core; time.sleep(2); ion.keydown(0); w = core.window; t0 = time.time(); f = [w.frames]
def seen(): n = w.frames; d = n-f[0]; f[0] = n; return ion.get_keys(), f"{d} images"
keys(t0, seen); k.quit()
