"""The interface on Linux: GTK 3, which comes with every desktop and knows Wayland, called through ctypes."""
import os
from ctypes import CDLL, CFUNCTYPE, PyDLL, Structure, byref, c_byte, c_char, c_char_p, c_double, c_int, c_uint, c_uint8, c_uint16, c_uint32, c_void_p, string_at

from .. import config, draw

class Pointer(c_void_p):
  """Given back as is to GTK, when ctypes turns a c_void_p into an int, passed as 32 bits."""

class Library(PyDLL):
  _func_restype_ = Pointer

gtk = Library("libgtk-3.so.0")  # it also gives access to GDK, GLib and cairo
result = CDLL("libgtk-3.so.0")  # the same, for the functions that return an int or let the script run
gtk.gdk_keyval_name.restype = gtk.gtk_file_chooser_get_filename.restype = c_char_p
SIGNAL, TIMER = CFUNCTYPE(c_int, *[c_void_p]*3), CFUNCTYPE(c_int, c_void_p)

for name in "GTK_PATH", "GTK_MODULES", "GTK_IM_MODULE_FILE": os.unsetenv(name)  # the ones of the snap of VS Code make GTK crash
os.putenv("NO_AT_BRIDGE", "1")  # it prints warnings outside of the desktops
gtk.gtk_disable_setlocale()
gtk.g_set_prgname(b"kandinsky")

class Key(Structure):  # GdkEventKey
  _fields_ = [("type", c_int), ("window", c_void_p), ("sent", c_byte), ("time", c_uint32), ("state", c_uint), ("value", c_uint),
              ("length", c_int), ("string", c_char_p), ("code", c_uint16), ("group", c_uint8)]


class Interface:
  def connect(self, widget, signal, action):
    self.callbacks.append(callback := SIGNAL(lambda _, data, __: action(data) == 1))
    gtk.g_signal_connect_data(widget, signal, callback, None, None, 0)

  def open(self, title, icon):
    if not result.gtk_init_check(None, None): raise RuntimeError("unable to open the window: no display")
    self.callbacks, self.checks, self.steps, self.timer = [], [], None, TIMER(lambda _: self.tick() or 0)
    self.window, self.bar, self.area, box = gtk.gtk_window_new(0), gtk.gtk_menu_bar_new(), gtk.gtk_drawing_area_new(), gtk.gtk_box_new(1, 0)
    # Config main window
    gtk.gtk_window_set_title(self.window, title.encode())
    gtk.gtk_window_set_icon_from_file(self.window, icon.encode(), None)
    gtk.gtk_window_set_position(self.window, 1)
    gtk.gtk_container_add(self.window, box)
    gtk.gtk_box_pack_start(box, self.bar, 0, 0, 0)
    gtk.gtk_widget_set_no_show_all(self.bar, config.NO_GUI)
    gtk.gtk_box_pack_end(box, self.area, 1, 1, 0)
    self.surface = gtk.cairo_image_surface_create_for_data(byref(c_char.from_buffer(draw.memory)), 1, config.WIDTH, config.TOTAL, config.WIDTH*4)
    self.connect(self.area, b"draw", self.draw)
    self.connect(self.area, b"size-allocate", self.allocated)
    self.connect(self.window, b"key-press-event", self.pressed)
    self.connect(self.window, b"key-release-event", lambda event: self.hold(Key.from_address(event).code))
    self.connect(self.window, b"focus-out-event", self.release_all)
    self.connect(self.window, b"delete-event", lambda _: self.close() or 1)

  def load(self, path):
    """Width and pixels of a PNG image, as 0xAARRGGBB."""
    image = gtk.cairo_image_surface_create_from_png(os.fsencode(path))
    width, height = result.cairo_image_surface_get_width(image), result.cairo_image_surface_get_height(image)
    return width, memoryview(string_at(gtk.cairo_image_surface_get_data(image), 4*width*height)).cast("I")

  def pressed(self, event):
    key = Key.from_address(event)
    name = chr(char) if 32 < (char := result.gdk_keyval_to_unicode(key.value)) < 127 else (gtk.gdk_keyval_name(key.value) or b"").decode()
    self.press(key.code, name, key.state)
    return name != "F10"  # opens the menus

  def add(self, menu, item, key="", action=None):
    if key: gtk.gtk_accel_label_set_accel(gtk.gtk_bin_get_child(item), ord(key), 4)  # with ctrl
    if action: self.connect(item, b"activate", lambda _: action())
    gtk.gtk_menu_shell_append(menu or self.bar, item)
    gtk.gtk_widget_show(item)
    return item

  def menu(self, parent, label, key=""):
    item = self.add(parent, gtk.gtk_menu_item_new_with_label(label.encode()), key)
    gtk.gtk_menu_item_set_submenu(item, menu := gtk.gtk_menu_new())
    return menu

  def item(self, menu, label, action=None, key=""):
    item = self.add(menu, gtk.gtk_menu_item_new_with_label(label.encode()), key, action)
    if not action: gtk.gtk_widget_set_sensitive(item, 0)
    return lambda label: gtk.gtk_menu_item_set_label(item, label.encode())

  def check_item(self, menu, label, option, value=True):
    """An option that is on or off or, with a value, one of its choices."""
    def wanted():
      return getattr(self, option) == value
    def activate():
      if result.gtk_check_menu_item_get_active(item) != wanted(): self.set(option, not wanted() if value is True else value)
    item = self.add(menu, gtk.gtk_check_menu_item_new_with_label(label.encode()), action=activate)
    gtk.gtk_check_menu_item_set_draw_as_radio(item, value is not True)
    gtk.gtk_check_menu_item_set_active(item, wanted())
    self.checks.append((item, wanted))

  def separator(self, menu):
    self.add(menu, gtk.gtk_separator_menu_item_new())

  def sync(self):
    for item, wanted in self.checks: gtk.gtk_check_menu_item_set_active(item, wanted())

  def resize(self, zoom, resizable):
    bar, width, height = c_int(), config.WIDTH*zoom, config.TOTAL*zoom
    gtk.gtk_widget_set_size_request(self.area, *(config.WIDTH, config.TOTAL) if resizable else (width, height))
    gtk.gtk_window_set_resizable(self.window, resizable)
    gtk.gtk_widget_show_all(self.window)
    gtk.gtk_widget_get_preferred_height(self.bar, byref(bar), None)
    gtk.gtk_window_resize(self.window, width, height+bar.value)

  def allocated(self, area):
    self.size = width, height = (c_int*4).from_address(area)[2:]
    around = result.gtk_widget_get_allocated_width(self.window)-width, result.gtk_widget_get_allocated_height(self.window)-height  # menus, title and shadow
    steps = around, 0 if result.gtk_window_is_maximized(self.window) else 8|32
    if steps != self.steps:  # Resizing ratio fix, the window goes from one zoom to another
      self.steps = steps
      gtk.gtk_window_set_geometry_hints(self.window, None, (c_int*14)(*[0]*4, *around, config.WIDTH, config.TOTAL), steps[1])
    self.resized(width, height)

  def draw(self, cr):
    cr, scale, (width, height) = Pointer(cr), self.scale, self.size
    gtk.cairo_set_source_rgb(cr, *[c_double()]*3)
    gtk.cairo_paint(cr)
    gtk.cairo_translate(cr, c_double((width-config.WIDTH*scale)//2), c_double((height-config.TOTAL*scale)//2))
    gtk.cairo_scale(cr, *[c_double(scale)]*2)
    gtk.cairo_set_source_surface(cr, self.surface, *[c_double()]*2)
    gtk.cairo_pattern_set_filter(gtk.cairo_get_source(cr), 3)  # nearest
    gtk.cairo_paint(cr)

  def show(self):
    gtk.cairo_surface_mark_dirty(self.surface)
    gtk.gtk_widget_queue_draw(self.area)

  def ask(self, title, question):
    dialog = gtk.gtk_message_dialog_new(self.window, 3, 2, 4, b"%s", question.encode())  # modal, question, yes and no
    gtk.gtk_window_set_title(dialog, title.encode())
    gtk.gtk_dialog_set_default_response(dialog, -8)
    answer = result.gtk_dialog_run(dialog)
    if answer != -1: gtk.gtk_widget_destroy(dialog)  # else, already destroyed with the window
    return answer == -8

  def browse(self, url):
    return result.gtk_show_uri(None, url.encode(), 0, None)

  def choose(self, name):
    dialog = gtk.gtk_file_chooser_native_new(b"Save as", self.window, 1, None, None)
    gtk.gtk_file_chooser_set_current_name(dialog, name.encode())
    gtk.gtk_file_chooser_set_do_overwrite_confirmation(dialog, 1)
    path = os.fsdecode(gtk.gtk_file_chooser_get_filename(dialog)) if result.gtk_native_dialog_run(dialog) == -3 else ""
    gtk.g_object_unref(dialog)
    return path

  def save(self, path, zoom):
    picture = gtk.gdk_pixbuf_get_from_surface(self.surface, 0, 0, config.WIDTH, config.TOTAL)
    zoomed = gtk.gdk_pixbuf_scale_simple(picture, config.WIDTH*zoom, config.TOTAL*zoom, 0)
    kind = {".jpg": b"jpeg", ".jpeg": b"jpeg", ".bmp": b"bmp"}.get(path.suffix.lower(), b"png")
    saved = result.gdk_pixbuf_savev(zoomed, os.fsencode(path), kind, None, None, None)
    for image in picture, zoomed: gtk.g_object_unref(image)  # destroy screenshot surfaces
    return saved

  def after(self, delay):
    gtk.g_timeout_add(delay, self.timer, None)

  def loop(self):
    result.gtk_main()

  def quit(self):
    gtk.gtk_widget_destroy(self.window)
    gtk.gdk_flush()
    gtk.gtk_main_quit()
