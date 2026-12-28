import sys; sys.argv = ["x", sys.executable]
src = open(__file__.replace("ptydebug", "ptytest")).read().split("\nclass Term:")
exec(src[0]+"\nclass Term:"+src[1][:src[1].index('return "stuck"')+len('return "stuck"')])
env["ION_OS_MODE"] = "0"
KEYS = "import ion, time, sys; ion.keydown(0); print('go', flush=True)\nend = time.time()+3\nwhile time.time() < end:\n  k = ion.get_keys()\n  if k: print(k, flush=True)\n  time.sleep(.05)\nprint('end')"
LOOP = "import ion, time\nion.keydown(0); print('go', flush=True)\nwhile True: time.sleep(.01)"
for name, code in ("keys", KEYS), ("loop", LOOP):
  for exact in True, False:
    t0 = time.time(); t = Term("-X", "faulthandler", "-c", code, exact=exact); print("==", name, "exact" if exact else "plain", "go:", t.wait(b"go"), f"after {time.time()-t0:.2f}s"); t.read(.3); print("state", t.local(), "alive", os.waitpid(t.pid, os.WNOHANG))
    try: t.send("\x1b[120;1:1u" if exact else "x"); t.read(.5); t.send("\x1b[120;1:3u" if exact else "x"); t.read(.5)
    except OSError as e: print("send:", e)
    try: r = t.end(4)
    except ChildProcessError as e: r = e
    print("exit", r, "\n", t.out.decode(errors="replace").replace("\x1b", "ESC")[-900:], flush=True)
