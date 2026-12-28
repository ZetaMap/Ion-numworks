"""A script using kandinsky and ion: does its window get the keys without any click?"""
import os, sys, time
f = open(sys.argv[1], "w", buffering=1)
if sys.argv[2] == "plain":
  import tkinter; r = tkinter.Tk(); r.geometry("300x200"); seen = []; r.bind("<KeyPress>", lambda e: seen.append(e.keysym)); f.write(f"pid {os.getpid()}\n"); r.after(7000, r.destroy); r.mainloop(); f.write(f"seen {seen}\n")
else:
  os.environ["ION_OS_MODE"] = "0"; import kandinsky as k, ion; from kandinsky.internal.core import core
  k.draw_string(sys.argv[2], 10, 10); f.write(f"pid {core.window.process.pid}\n"); seen, end = [], time.time()+7
  while time.time() < end:
    for x in ion.get_keys(): x in seen or seen.append(x)
    time.sleep(.01)
  f.write(f"seen {seen}\n"); k.quit()
