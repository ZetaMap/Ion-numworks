import sys; sys.argv = ["x", sys.executable]
src = open(__file__.replace("ptydebug", "ptytest")).read().split("\nclass Term:")
exec(src[0]+"\nclass Term:"+src[1][:src[1].index('return "stuck"')+len('return "stuck"')])
for name, code in ("tty only", "import sys, termios, os; print(sys.stdin.isatty(), termios.tcgetattr(0)[3], os.ttyname(0), os.tcgetpgrp(0) == os.getpgrp())"), ("ion", "import ion, time, sys; print('imported', flush=True); print(ion.keydown(0), [type(b).__name__ for b in sys.modules['ion.internal.backend'].backends], flush=True)\nend = time.time()+3\nwhile time.time() < end: k = ion.get_keys(); k and print(k, flush=True); time.sleep(.05)\nprint('end')"):
  for exact in True, False:
    t = Term("-X", "faulthandler", "-c", code, exact=exact); t.read(2)
    try: t.send("\x1b[A" if not exact else "\x1b[120;1:1u"); t.read(.4); print("state", t.local())
    except OSError as e: print("send:", e)
    print("==", name, "exact" if exact else "plain", "exit", t.end(5), "\n", t.out.decode(errors="replace").replace("\x1b", "ESC")[-1500:], flush=True)
