from common import *
import signal
def run(name, code, act, want):
  p = subprocess.Popen([sys.executable, "-c", "import kandinsky as k, time\nk.fill_rect(0, 0, 320, 222, 'red')\nprint('go', flush=True)\n"+code], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); p.stdout.readline(); time.sleep(1.5)
  child = subprocess.run(["pgrep", "-P", str(p.pid)], capture_output=True, text=True).stdout.split(); act(p)
  try: out, _ = p.communicate(timeout=6)
  except subprocess.TimeoutExpired: p.kill(); out = "STUCK "+(p.communicate()[0] or "")
  time.sleep(1.3); left = [c for c in child if subprocess.run(["ps", "-p", c], capture_output=True).returncode == 0]
  print("ok  " if p.returncode in want and not left else "FAIL", name, "exit", p.returncode, "| window left:", left, "|", out.strip().replace("\n", " ~ ")[-160:], flush=True)
def key(code): return lambda p: (post(code, True), post(code, False))
def q(p): post(59, True); post(12, True, 0x40001); post(12, False, 0x40001); post(59, False)
run("popup of the end, Return", "", lambda p: (picture("popup"), key(36)(p)), [0]); run("quit()", "k.quit()", lambda p: None, [0]); run("exit(3) and Return", "import sys; sys.exit(3)", key(36), [3])
loop = "while True: k.set_pixel(1, 1, 'blue')"
run("ctrl+q in a loop", loop, q, [1, 130, -2]); run("ctrl+c in the terminal", loop, lambda p: (p.send_signal(signal.SIGINT), time.sleep(.6), key(36)(p)), [1, 130, -2]); run("SIGTERM", loop, lambda p: p.terminate(), [-15]); run("SIGKILL", loop, lambda p: p.kill(), [-9])
