import base64, os, subprocess, sys, time
import Quartz

KEYS = dict(LEFT=123, RIGHT=124, DOWN=125, UP=126, OK=36, BACK=117, HOME=53, ONOFF=119, SHIFT=56, ALPHA=59, XNT=7, VAR=9, BACKSPACE=51, EXP=14, LN=45, LOG=37, IMAGINARY=34, COMMA=43,
            SINE=1, COSINE=8, TANGENT=17, PI=35, SQRT=15, SEVEN=26, EIGHT=28, NINE=25, FOUR=21, FIVE=23, SIX=22, DIVISION=44, ONE=18, TWO=19, THREE=20, MINUS=27, ZERO=29, DOT=47, ANS=0)
SHIFTED = dict(TOOLBOX=39, POWER=22, SQUARE=47, LEFTPARENTHESIS=25, RIGHTPARENTHESIS=29, MULTIPLICATION=28, PLUS=24, EE=18, EXE=36)

def post(code, down, flags=0):
  event = Quartz.CGEventCreateKeyboardEvent(None, code, down)
  if code in (56, 59): flags |= (0x20002 if code == 56 else 0x40001) if down else 0
  Quartz.CGEventSetFlags(event, flags | (0xa00000 if 123 <= code <= 126 else 0x800000 if code in (117, 119) else 0) | 0x100)
  Quartz.CGEventPost(Quartz.kCGHIDEventTap, event); time.sleep(.12)

def front():
  ws = Quartz.CGWindowListCopyWindowInfo(Quartz.kCGWindowListOptionOnScreenOnly, 0) or ()
  return [(w["kCGWindowOwnerPID"], w.get("kCGWindowOwnerName"), w["kCGWindowLayer"], int(w["kCGWindowBounds"]["Width"]), int(w["kCGWindowBounds"]["Height"])) for w in ws]

def picture(name, width=640):
  subprocess.run(["screencapture", "-x", "/tmp/p.png"], timeout=8); subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "45", "-Z", str(width), "/tmp/p.png", "--out", "/tmp/p.jpg"], capture_output=True)
  if os.path.exists("/tmp/p.jpg"): print(f"PICTURE {name} {base64.b64encode(open('/tmp/p.jpg', 'rb').read()).decode()}", flush=True); os.remove("/tmp/p.jpg")
  else: print("no picture", name)

def press_all(ion):
  bad, slow = [], 0
  def one(name, code, shifted):
    if shifted: post(56, True)
    post(code, True, 0x20002 if shifted else 0); a = ion.keydown(getattr(ion, "KEY_"+name)), sorted(ion.get_keys())
    post(code, False, 0x20002 if shifted else 0)
    if shifted: post(56, False)
    time.sleep(.04); b = sorted(ion.get_keys())
    if not a[0] or b: bad.append((name, a, b))
  for shifted, keys in (False, KEYS), (True, SHIFTED):
    for n, c in keys.items():
      one(n, c, shifted)
      if bad and bad[-1][0] == n:  # these machines are slow, try once more
        first = bad.pop(); one(n, c, shifted); slow += 1
        if bad and bad[-1][0] == n: bad[-1] += first[1:]
  print(f"{len(KEYS)+len(SHIFTED)-len(bad)}/{len(KEYS)+len(SHIFTED)} keys ok, {slow} tried twice", *bad[:12], sep="\n  ", flush=True)

def until_seen(ion):
  """Press x until ion sees it: how long does the window take to get the keyboard?"""
  begin = time.time(); n = 0
  while time.time() < begin+15:
    post(7, True); n += 1; seen = ion.keydown(ion.KEY_XNT); post(7, False)
    if seen: break
    if n < 4 or n % 8 == 0: print(f"  {time.time()-begin:.1f}s: nothing, active:", subprocess.run([sys.executable, "-c", "from AppKit import NSWorkspace; print(NSWorkspace.sharedWorkspace().frontmostApplication().localizedName())"], capture_output=True, text=True).stdout.strip())
  print(f"x seen after {n} times, {time.time()-begin:.1f}s", flush=True)
