"""The menus of the window, their shortcuts and what they do."""
import sys
from contextlib import suppress
from datetime import datetime
from itertools import count
from pathlib import Path
from subprocess import Popen

from .. import backend, config

AUTHOR = "https://github.com/ZetaMap"
REPO, ION = AUTHOR+"/Kandinsky-Numworks", AUTHOR+"/Ion-numworks"


class Menus(backend.Interface):
  os, model, zoom, scale, resizable, paused = config.OS_MODE, config.MODEL, config.ZOOM, config.ZOOM, False, False

  def add_menus(self):
    # Menus
    about, help, options = (self.menu(None, label) for label in ("About", "Help", "Options"))
    def link(menu, label, url):
      self.item(menu, label, lambda: self.visit(url))

    ## About menu
    link(about, "GitHub project", REPO)
    link(about, "Documentation", REPO+"#usable-content")
    link(about, "An issue? Open one", REPO+"/issues/new")
    clicks = count(1)
    def author():
      self.visit(AUTHOR)
      if next(clicks) == 3:
        self.separator(about)
        self.item(about, "3D engine demo", lambda: Popen([sys.executable, str(Path(__file__).parents[2]/"demo_3d.py")]))
    self.item(about, "Made by ZetaMap", author)

    ## Help menu
    self.shortcuts, shortcuts = {}, self.menu(help, "Shortcuts")
    # Bind shortcuts
    def shortcut(key, label, action):
      self.shortcuts[key] = action
      self.item(shortcuts, f"CTRL+{key.upper()}: {label}")
    shortcut("q", "Close window", self.close)
    shortcut("o", "change OS", lambda: self.cycle("os", range(len(config.OS))))
    shortcut("m", "change Model", lambda: self.cycle("model", [i for i, (_, ratio) in enumerate(config.MODELS) if ratio]))
    shortcut("s", "take screenshot", self.screenshot)
    shortcut("p", "pause/resume", lambda: self.set("paused", not self.paused))
    shortcut("z", "change zoom", lambda: self.cycle("zoom", config.ZOOMS))
    self.separator(help)
    link(help, "Ion keyboard", ION+"#numworks-keyboard-association")
    link(help, "Check FAQ", REPO+"/blob/HEAD/FAQ.md")

    ## Options menu
    systems, models, zooms = self.menu(options, "OS", "o"), self.menu(options, "Model", "m"), self.menu(options, "Zoom", "z")
    ## OS menu
    for i, (name, *_) in enumerate(config.OS): self.check_item(systems, name, "os", i)
    self.separator(systems)
    self.item(systems, "Initial mode: "+config.OS[config.OS_MODE][0])
    ## Model menu
    for i, (name, ratio) in enumerate(config.MODELS): self.check_item(models, name, "model", i) if ratio else self.item(models, name)
    self.separator(models)
    self.item(models, "Initial model: "+config.MODELS[config.MODEL][0])

    for i in config.ZOOMS: self.check_item(zooms, f"x{i}", "zoom", i)
    self.separator(options)
    ## Screenshot button
    self.item(options, "Screenshot", self.screenshot, "s")
    ## Pause button
    self.rename_pause = self.item(options, "Pause", self.shortcuts["p"], "p")
    ## Resizing
    self.check_item(options, "Allow resizing", "resizable")

  def set(self, option, value):
    setattr(self, option, value)
    self.sync()
    self.rename_pause("Resume" if self.paused else "Pause")
    if option in ("zoom", "resizable"): self.resize(self.zoom, self.resizable)
    self.header()

  def resized(self, width, height):
    """The drawing fills the window, and the zoom follows when the user can resize it."""
    self.scale, self.dirty = max(1, min(width//config.WIDTH, height//config.TOTAL)), True
    if self.resizable:
      self.zoom = self.scale
      self.sync()

  def cycle(self, option, values):
    self.set(option, next((v for v in values if v > getattr(self, option)), values[0]))

  def visit(self, url, folder=None):  # To open links in menus
    with suppress(OSError):  # WSL often has nothing to open them, but Windows has
      self.browse(url) or Popen(["explorer.exe", "."] if folder else ["rundll32.exe", "url.dll,FileProtocolHandler", url], cwd=folder)

  def screenshot(self):
    path = Path(f"{datetime.now():Screenshot_%Y%m%d-%H%M%S.png}").absolute()
    paused, self.paused = self.paused, True  # Pause events
    if self.save(path, self.zoom):
      if self.ask("Screenshot", f"Screenshot saved at:\n{path}\n\nOpen folder?"): self.visit(path.parent.as_uri(), path.parent)
    elif self.ask("Screenshot", f"Error, can't write in folder:\n{path.parent}\n\nSave elsewhere?"):
      if other := self.choose(path.name): self.save(Path(other), self.zoom)
    self.paused = paused  # Screenshot finished, unpause events
