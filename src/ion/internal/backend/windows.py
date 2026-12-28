"""The keys held down in the windows of Windows."""
from ctypes import WINFUNCTYPE, WinDLL, byref, c_int, c_size_t, c_ssize_t, c_ubyte, c_ulong, c_void_p, create_unicode_buffer, sizeof

from .base import Keyboard

user32, kernel32, ntdll = WinDLL("user32"), WinDLL("kernel32"), WinDLL("ntdll")
user32.GetKeyboardLayout.restype = c_void_p


class WindowsKeyboard(Keyboard):
  def read_keys(self):
    codes, state = [code for code in range(8, 256) if user32.GetAsyncKeyState(code) & 0x8000], (c_ubyte*256)()
    for code in codes: state[code] = 128
    if not state[165]: state[17] = 0  # ctrl changes the characters, except with alt gr
    state[20] = user32.GetKeyState(20) & 1
    layout = c_void_p(user32.GetKeyboardLayout(user32.GetWindowThreadProcessId(user32.GetForegroundWindow(), None)))
    return [self.name(code, state, layout) for code in codes]

  def name(self, code, state, layout):
    if 48 <= code < 58 and state[20] and not state[16]: return chr(code)  # caps lock gives the digits of AZERTY
    typed = create_unicode_buffer(8)
    user32.ToUnicodeEx(code, 0, state, typed, len(typed), 4, layout)
    return typed[0] if typed[0].isprintable() else f"#{code}"

  def find_console(self):
    window = user32.GetAncestor(kernel32.GetConsoleWindow(), 3)  # Windows Terminal owns it without being a parent of the script
    return user32.IsWindowVisible(window) and self.owner(window) or super().find_console()

  def owner(self, window):
    pid = c_ulong()
    user32.GetWindowThreadProcessId(window, byref(pid))
    return pid.value

  def window_pids(self):
    pids = set()
    user32.EnumWindows(WINFUNCTYPE(c_int, c_int, c_ssize_t)(lambda w, _: user32.IsWindowVisible(w) and pids.add(self.owner(w)) or 1), 0)
    return pids

  def parent(self, pid):
    info, process = (c_size_t*6)(), kernel32.OpenProcess(0x1000, 0, pid)  # PROCESS_BASIC_INFORMATION
    ntdll.NtQueryInformationProcess(process, 0, info, sizeof(info), None)
    kernel32.CloseHandle(process)
    return info[5]

  def focus(self):
    return self.owner(user32.GetForegroundWindow())
