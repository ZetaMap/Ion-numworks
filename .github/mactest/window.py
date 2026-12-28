from common import *
os.environ["KANDINSKY_OS_MODE"] = "0"; os.environ["ION_OS_MODE"] = "0"
t = time.time(); import kandinsky as k; print(f"kandinsky imported in {time.time()-t:.2f}s", flush=True)
from kandinsky.internal.core import core
w = core.window; k.fill_rect(20, 20, 100, 60, "red"); k.draw_string("Real Mac!", 100, 100); k.fill_circle(250, 60, 30, "blue"); time.sleep(1.5)
f, t = w.frames, time.time(); time.sleep(2); print(f"{(w.frames-f)/(time.time()-t):.0f} images/s when idle")
f, t, n = w.frames, time.time(), 0
while time.time()-t < 2: k.set_pixel(n%320, 200, "green"); n += 1
print(f"{(w.frames-f)/2:.0f} images/s while drawing, {n/2:.0f} set_pixel/s"); print("pixel", k.get_pixel(30, 30), k.get_pixel(250, 60))
t = time.time(); k.wait_vblank(); print(f"wait_vblank: {1000*(time.time()-t):.0f} ms")
ws = front(); print("windows from the front:", ws[:8]); print("kandinsky is in front:", next((p for p, _, layer, *_ in ws if layer == 0), 0) == w.process.pid, "| child", w.process.pid)
picture("window")
import ion; ion.keydown(0)
def click(x, y):
  for kind in Quartz.kCGEventMouseMoved, Quartz.kCGEventLeftMouseDown, Quartz.kCGEventLeftMouseUp: Quartz.CGEventPost(Quartz.kCGHIDEventTap, Quartz.CGEventCreateMouseEvent(None, kind, (x, y), 0)); time.sleep(.1)
b = next(x["kCGWindowBounds"] for x in Quartz.CGWindowListCopyWindowInfo(1, 0) if x["kCGWindowOwnerPID"] == w.process.pid); click(b["X"]+b["Width"]/2, b["Y"]+b["Height"]/2); time.sleep(.8); press_all(ion)
post(59, True); post(31, True, 0x40001); post(31, False, 0x40001); post(59, False); time.sleep(.2); print("ctrl+o changed the OS:", w.os == 1, "| held:", ion.get_keys())
post(59, True); post(35, True, 0x40001); post(35, False, 0x40001); post(59, False); time.sleep(.2); print("ctrl+p paused:", w.paused)
post(59, True); post(35, True, 0x40001); post(35, False, 0x40001); post(59, False); time.sleep(.2); print("ctrl+p resumed:", not w.paused)
post(59, True); post(6, True, 0x40001); post(6, False, 0x40001); post(59, False); time.sleep(.6); print("ctrl+z, size of the window:", [x for x in front() if x[0] == w.process.pid][:2]); picture("zoomed")
k.quit()
try: k.set_pixel(0, 0, "red")
except KeyboardInterrupt as e: print("after quit():", e)
t = time.time(); w.process.wait(5); print(f"the window closed in {time.time()-t:.2f}s, code {w.process.returncode}")
