"""Like a real terminal: a shell owns it, and the script is killed inside"""
import subprocess, sys; PY = sys.argv[1]
src = open(__file__.replace("ptykill", "ptytest")).read().split("\nfor exact in (True, False):")[0]; exec(src)
def shell(code, exact): t = Term("-c", "import os; os.execv('/bin/bash', ['bash', '-c', '''%s -c \"%s\"; echo code $?; sleep 2''' ])" % (PY, code), exact=exact); return t
for exact in True, False:
  for sig in signal.SIGKILL, signal.SIGTERM, signal.SIGHUP, signal.SIGINT:
    t = shell("import ion, time, os; ion.keydown(0); print(os.getpid(), chr(103)+chr(111), flush=True); time.sleep(9)", exact); t.wait(b" go"); t.read(.3); before = t.local(); n = len(t.out)
    pid = int(re.search(rb"(\d+) go", t.out)[1]); os.kill(pid, sig); t.wait(b"code"); t.read(.4)
    check(f"{'exact' if exact else 'plain'}, {sig.name}: terminal restored", before == (False, False) and t.local() == (True, True) and (b"\x1b[<u" in t.out[n:]) == exact, (before, t.local(), t.out[n:])); os.kill(t.pid, 9); os.waitpid(t.pid, 0)
t = Term("-c", "import ion, time\nion.keydown(0); print('go', flush=True); x = input('name? '); print('got', repr(x), flush=True)\nion.keydown(0); print('again', flush=True)\nfor i in range(30): print(sorted(ion._ion.held()), flush=True); time.sleep(.05)", exact=False)
t.wait(b"name?"); t.read(.3); t.send("zeta\n"); t.wait(b"again"); t.read(.3)
for i in range(12): t.send("\x1b[D"); time.sleep(.04)
t.end(); check("plain: key read again after input()", b"[0]" in t.out and t.out.rstrip().endswith(b"[]"), t.out[-300:])
t = Term("-q", "-i", "-c", "import ion; ion.keydown(0)", exact=False); t.read(3); t.send("6*7\r"); check("plain: interactive prompt", t.wait(b"42"), t.out[-300:]); t.send("exit()\r"); t.end()
