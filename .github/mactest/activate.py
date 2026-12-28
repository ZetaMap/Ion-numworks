from common import *
import kandinsky.internal.mac as m
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(m.__file__)+"/window.py"; s = open(W).read(); a = "  Window().loop()\n"; assert s.count(a) == 1
open(W, "w").write(s.replace(a, '''  from ctypes import c_bool, c_int, c_long, c_uint32, byref
  def send(target, name, *types_values, result=c_void_p):
    f = CFUNCTYPE(result, c_void_p, c_void_p, *types_values[::2])(("objc_msgSend", objc)); return f(target, objc.sel_registerName(name), *types_values[1::2])
  def activate(way):
    app = send(objc.objc_getClass(b"NSApplication"), b"sharedApplication")
    if way == "ignoring": send(app, b"activateIgnoringOtherApps:", c_bool, True)
    if way == "activate": send(app, b"activate")
    if way == "running": send(send(objc.objc_getClass(b"NSRunningApplication"), b"currentApplication"), b"activateWithOptions:", c_long, 3, result=c_bool)
    if way == "carbon":
      cs = CDLL("/System/Library/Frameworks/ApplicationServices.framework/ApplicationServices"); psn = (c_uint32*2)(0, 2); cs.SetFrontProcess(psn)
    if way == "force": w.root.lift(); w.root.focus_force()
  w = Window(); way = os.environ.get("KWAY", ""); w.root.after(300, lambda: activate(way)); w.loop()
'''))
def active():
  try: return subprocess.run([sys.executable, "-c", "from AppKit import NSWorkspace\na = NSWorkspace.sharedWorkspace().frontmostApplication(); print(a.processIdentifier(), a.localizedName())"], capture_output=True, text=True, timeout=6).stdout.strip() or "?"
  except subprocess.TimeoutExpired: return "? too slow"
L = "/tmp/probe.log"
def read(): return open(L).read() if os.path.exists(L) else ""
def wait(what, t):
  end = time.time()+t
  while time.time() < end and what not in read(): time.sleep(.1)
print("active at first:", active(), flush=True); where = sys.argv[1]
for way in sys.argv[2:]:
  if os.path.exists(L): os.remove(L)
  cmd = f"KWAY={way} {sys.executable} {HERE}/probe.py {L} {way}"
  if where == "runner": subprocess.run(["open", "-a", "Finder"], timeout=5); time.sleep(.5); p = subprocess.Popen(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=open("/tmp/err", "w"))
  else: open("/tmp/p.command", "w").write(f"#!/bin/bash\n{cmd} 2> /tmp/err\n"); os.chmod("/tmp/p.command", 0o755); subprocess.run(["open", "-a", "Terminal", "/tmp/p.command"], timeout=5)
  wait("pid", 9); time.sleep(1.8); now = active(); pid = (read().split()+["-", "-"])[1]; post(7, True); time.sleep(.2); post(7, False); wait("seen", 8)
  print(f"{where:9} {way:9} active: {now.split()[0] == pid} ({now}) | {(read().split(chr(10))+['', ''])[1]} {open('/tmp/err').read()[-200:]}", flush=True)
  if way in ("nothing", "plain"): picture(where+way)
  subprocess.run(["pkill", "-f", "probe.py"])
