"""The keys that the GTK 3 terminals tell to the screen readers. It's the only way to have them all with Wayland."""
from ctypes import CDLL, CFUNCTYPE, byref, c_char_p, c_int, c_short, c_void_p
from threading import Thread

from .base import Keyboard

gio = CDLL("libgio-2.0.so.0")
gio.g_dbus_address_get_for_bus_sync.restype = gio.g_dbus_connection_new_for_address_sync.restype = c_void_p
gio.g_dbus_connection_call_sync.restype = gio.g_variant_parse.restype = gio.g_dbus_message_get_body.restype = c_void_p
gio.g_dbus_message_get_member.restype = c_char_p

BUS = b"org.a11y.Bus", b"/org/a11y/bus", b"org.a11y.Bus", b"GetAddress"
MONITOR = b"org.freedesktop.DBus", b"/org/freedesktop/DBus", b"org.freedesktop.DBus.Monitoring", b"BecomeMonitor"
REGISTRY = b"org.a11y.atspi.Registry", b"/org/a11y/atspi/registry/deviceeventcontroller", b"org.a11y.atspi.DeviceEventController", b"RegisterKeystrokeListener"


class AccessibilityKeyboard(Keyboard):
  focused = heard = False  # whether the terminal has the focus, and whether it tells its keys

  def __init__(self):
    super().__init__()
    self.pressed = {}  # physical key: its name
    self.filter = CFUNCTYPE(c_void_p, c_void_p, c_void_p, c_int, c_void_p)(self.receive)
    Thread(target=self.connect, name="Ion", daemon=True).start()  # the service can take time to start

  def connect(self):
    session = self.open(gio.g_dbus_address_get_for_bus_sync(2, None, None))
    answer = session and gio.g_dbus_connection_call_sync(session, *BUS, None, None, 0, -1, None, None)
    if not answer: return
    address = c_void_p()
    gio.g_variant_get(c_void_p(answer), b"(&s)", byref(address))
    # The terminals only tell their keys if there is a listener, but they wait for its answer, so a busy script would block them.
    # This one only asks for the clicks (4), so nobody waits for it at a key, and another connection reads what the terminals say
    listener, monitor = self.open(address.value), self.open(address.value)
    if not (listener and monitor): return
    gio.g_dbus_connection_add_filter(monitor, self.filter, None, None)
    self.call(monitor, MONITOR, "(['member=NotifyListenersSync'], uint32 0)")
    self.call(listener, REGISTRY, "(objectpath '/ion', @a(iisi) [], uint32 0, uint32 4, (false, false, false))")

  def open(self, address):
    return c_void_p(address and gio.g_dbus_connection_new_for_address_sync(c_void_p(address), 9, None, None, None))

  def call(self, bus, method, arguments):
    arguments = c_void_p(gio.g_variant_parse(None, arguments.encode(), None, None, None))
    gio.g_dbus_connection_call(bus, *method, arguments, None, 0, -1, None, None, None)

  def receive(self, _, message, incoming, __):
    if not incoming: return message
    message = c_void_p(message)
    if gio.g_dbus_message_get_member(message) == b"NotifyListenersSync":
      released, symbol, code, state, text = c_int(), c_int(), c_short(), c_short(), c_char_p()
      gio.g_variant_get(c_void_p(gio.g_dbus_message_get_body(message)), b"((uinni&sb))",
                        byref(released), byref(symbol), byref(code), byref(state), None, byref(text), None)
      if released: self.pressed.pop(code.value, None)
      elif self.focused:
        self.heard = True
        self.pressed[code.value] = self.name(symbol.value, code.value, state.value, text.value.decode())
    gio.g_object_unref(message)

  def name(self, symbol, code, state, text):
    if state&3 == 2 and 10 <= code < 20: return str((code-9)%10)  # caps lock gives the digits of AZERTY
    return chr(symbol) if 32 < symbol < 127 else text  # ctrl changes the text

  def set_focus(self, focused):
    self.focused = focused
    self.pressed.clear()

  def read_keys(self):
    return [*self.pressed.values()]
