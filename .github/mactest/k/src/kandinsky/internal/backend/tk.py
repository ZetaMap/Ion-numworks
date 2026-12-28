"""The interface on Windows and macOS: tkinter, whose menus and popups are the ones of the system. Also for Linux without GTK."""
import gc, sys
from contextlib import suppress
from shutil import which
from subprocess import Popen
from tkinter import IntVar, Label, Menu, PhotoImage, TclError, Tk
from tkinter.filedialog import asksaveasfilename
from tkinter.messagebox import askyesno

from .. import config, draw

LINUX, WINDOWS = sys.platform == "linux", sys.platform == "win32"
if WINDOWS:
  from os import startfile
  from ctypes import WINFUNCTYPE, WinDLL, c_int, c_size_t, c_ssize_t, c_ubyte, c_uint, create_unicode_buffer
  user32, board, typed = WinDLL("user32"), (c_ubyte*256)(), create_unicode_buffer(8)
  MESSAGE = c_ssize_t, c_uint, c_size_t, c_ssize_t  # window, message and its two parameters
  PROC = WINFUNCTYPE(c_ssize_t, *MESSAGE)
  set_proc = getattr(user32, "SetWindowLongPtrW", user32.SetWindowLongW)  # the first one is missing on 32 bits
  set_proc.argtypes, user32.CallWindowProcW.argtypes = (c_ssize_t, c_int, PROC), (c_ssize_t, *MESSAGE)
  set_proc.restype = user32.CallWindowProcW.restype = c_ssize_t
SHOW = """image create photo small
image create photo big
proc show {pixels scale} {
  small put $pixels -format ppm
  big copy small -shrink -zoom $scale
}"""  # in Tcl, because each call from Python waits for its turn when the script is busy


class Interface:
  PHYSICAL = 0

  def open(self, title, icon):
    self.root = root = Tk(className="kandinsky")
    self.bar, self.timer, self.checks, self.released = Menu(root), root.register(self.tick), {}, {}
    self.frame = bytearray(b"P6 %d %d 255\n" % (config.WIDTH, config.TOTAL)) + bytes(3*config.WIDTH*config.TOTAL)
    root.tk.eval(SHOW)
    # Config main window
    root.title(title)
    root.iconphoto(True, PhotoImage(file=icon))
    root.protocol("WM_DELETE_WINDOW", self.close)
    root.config(width=config.WIDTH, height=config.TOTAL, menu="" if config.NO_GUI else self.bar)  # default size
    root.pack_propagate(False)
    root.wm_grid(1, 1, config.WIDTH, config.TOTAL)  # sizes are now zooms
    root.minsize(1, 1)
    root.maxsize(30, 30)  # else, it can't fill the screen
    label = Label(root, image="big", bd=0, bg="black")
    label.pack(fill="both", expand=True)
    label.bind("<Configure>", lambda event: self.resized(event.width, event.height))
    root.bind("<KeyPress>", self.pressed)
    root.bind("<KeyRelease>", self.release)
    root.bind("<FocusOut>", self.release_all)
    if LINUX: root.tk.call("tk", "useinputmethods", False)  # input methods hide the dead keys, like ^ on AZERTY

  def load(self, path):
    """Width and pixels of a PNG image, as 0xAARRGGBB."""
    image = PhotoImage(file=path)
    places = [(x, y) for y in range(image.height()) for x in range(image.width())]
    return image.width(), [0 if image.transparency_get(*place) else int("ff%02x%02x%02x" % image.get(*place), 16) for place in places]

  def pressed(self, event):
    code, name = event.keycode>>self.PHYSICAL, event.char
    if code in self.released: self.root.after_cancel(self.released.pop(code))
    if WINDOWS and event.keysym == "Multi_key":  # dead key, like ^ on AZERTY
      user32.GetKeyboardState(board)
      user32.ToUnicode(code, 0, board, typed, len(typed), 4)
      name = typed[0]
    elif len(name) != 1 or not "!" <= name <= "~":  # not a character, changed by ctrl or merged with a dead key
      name = chr(event.keysym_num) if 32 < event.keysym_num < 127 else event.keysym
    self.press(code, name, event.state)

  def release(self, event):  # late, because X11 repeats a held key by releasing and pressing it again
    code = event.keycode>>self.PHYSICAL
    self.released[code] = self.root.after(10, self.hold, code)

  def menu(self, parent, label, key=""):
    (parent or self.bar).add_cascade(label=label, menu=(menu := Menu(self.root, tearoff=False)), accelerator=key and "Ctrl+"+key.upper())
    return menu

  def item(self, menu, label, action=None, key=""):
    menu.add_command(label=label, command=action or "", accelerator=key and "Ctrl+"+key.upper(), state="normal" if action else "disabled")
    index = menu.index("end")
    return lambda label: menu.entryconfig(index, label=label)

  def check_item(self, menu, label, option, value=True):
    """An option that is on or off or, with a value, one of its choices."""
    if option not in self.checks: self.checks[option] = IntVar(value=getattr(self, option))
    var, (add, options) = self.checks[option], (menu.add_checkbutton, {}) if value is True else (menu.add_radiobutton, {"value": value})
    add(label=label, variable=var, command=lambda: self.set(option, var.get()), **options)

  def separator(self, menu):
    menu.add_separator()

  def sync(self):
    for option, var in self.checks.items(): var.set(getattr(self, option))

  def resize(self, zoom, resizable):
    x, y = (self.root.winfo_screenwidth()-config.WIDTH*zoom)//2, (self.root.winfo_screenheight()-config.TOTAL*zoom)//2
    if LINUX: self.root.resizable(True, True)  # fix for KDE, which ignores the size of a window that is not
    self.root.geometry(f"{zoom}x{zoom}+{max(0, x)}+{max(0, y)}")
    if self.root.resizable() != (resizable, resizable):
      self.root.resizable(resizable, resizable)
      if WINDOWS:  # Tk has made another window
        self.root.focus_force()
        if resizable:
          self.proc = PROC(self.snap)
          self.default = set_proc(int(self.root.wm_frame(), 16), -4, self.proc)

  # Resizing ratio fix, because Tk doesn't tell the grid to Windows
  def snap(self, window, message, edge, area):
    if message != 0x214 or edge > 8: return user32.CallWindowProcW(self.default, window, message, edge, area)  # not WM_SIZING
    area, outer, inner, mouse = (c_int*4).from_address(area), (c_int*4)(), (c_int*4)(), (c_int*2)()
    user32.GetWindowRect(c_ssize_t(window), outer)
    user32.GetClientRect(c_ssize_t(window), inner)
    user32.GetCursorPos(mouse)
    for i, size, side in (0, config.WIDTH, edge%3), (1, config.TOTAL, edge//3):  # side held: 1 left or top, 2 right or bottom
      if side:
        sign, fixed, around = 2*side-3, area[i+4-2*side], outer[i+2]-outer[i]-inner[i+2]
        area[i+2*side-2] = fixed + sign*(max(1, round((sign*(mouse[i]-fixed)-around)/size))*size+around)
    return 1

  def show(self):
    for i in range(3): self.frame[i-3*config.WIDTH*config.TOTAL::3] = draw.memory[2-i::4]
    self.root.tk.call("show", bytes(self.frame), self.scale)

  def ask(self, title, question):
    with suppress(TclError): return askyesno(title, question, parent=self.root)

  def browse(self, url):
    return startfile(url) or True if WINDOWS else which("xdg-open") and Popen(["xdg-open", url])

  def choose(self, name):
    with suppress(TclError): return asksaveasfilename(defaultextension=".png", filetypes=[("PNG", ".png")], initialfile=name, parent=self.root)

  def save(self, path, *_):
    with suppress(TclError): return self.root.tk.call("big", "write", str(path), "-format", "png") or True

  def after(self, delay):
    self.root.tk.call("after", delay, self.timer)

  def loop(self):
    self.root.mainloop()
    vars(self).clear()  # Tcl aborts when another thread frees its objects
    gc.collect()

  def quit(self):
    self.root.destroy()
