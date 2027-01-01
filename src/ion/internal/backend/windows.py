"""The keys held down in the windows of Windows."""
from ctypes import WINFUNCTYPE, WinDLL, byref, c_int, c_size_t, c_ssize_t, c_ulong, sizeof

from .listener import ListenerKeyboard

user32, kernel32, ntdll = WinDLL("user32"), WinDLL("kernel32"), WinDLL("ntdll")


class WindowsKeyboard(ListenerKeyboard):
  def digit(self, code):
    if 96 <= code < 106: return chr(code-48)  # numpad
    if 48 <= code < 58 and user32.GetKeyState(20) & 1 and not user32.GetAsyncKeyState(16) & 0x8000: return chr(code)  # caps lock gives the digits of AZERTY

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
