"""Run Origin through its normal GUI instance instead of a hidden COM server.

Why: graphs exported from a hidden/embedded Origin instance
(``op.set_show(False)`` or ``Origin64.exe -Embedding``) can come out with a
short horizontal stroke drawn above text, especially bold text. The .opju is
fine and changing fonts, formats or templates does not help. Exporting from a
normal, visible Origin window does not show the artifact. So: start the GUI
first, then ``op.attach()`` to it.

Important: do not call any other ``originpro`` function before
:func:`open_gui` -- the first call would start a hidden instance.
"""

import ctypes
import glob
import os
from ctypes import wintypes
import subprocess
import time
from pathlib import Path

import originpro as op


def find_origin_exe() -> str:
    """Locate Origin64.exe: ``$ORIGIN_EXE`` first, then Program Files."""
    env = os.environ.get("ORIGIN_EXE")
    if env and Path(env).is_file():
        return env
    roots = [os.environ.get("ProgramFiles", r"C:\Program Files"),
             os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")]
    hits = []
    for root in roots:
        hits += glob.glob(os.path.join(root, "OriginLab", "*", "Origin64.exe"))
    if not hits:
        raise FileNotFoundError(
            "Origin64.exe not found; set the ORIGIN_EXE environment variable.")
    return sorted(hits)[-1]  # newest version folder


def _has_main_window(pid: int) -> bool:
    """True once process ``pid`` owns a visible, titled top-level window."""
    user32 = ctypes.windll.user32
    found = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def callback(hwnd, _):
        owner = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
        if (owner.value == pid and user32.IsWindowVisible(hwnd)
                and user32.GetWindowTextLengthW(hwnd) > 0):
            found.append(hwnd)
            return False
        return True

    user32.EnumWindows(callback, 0)
    return bool(found)


def open_gui(project=None, exe: str | None = None, timeout: float = 120.0,
             settle: float = 3.0) -> None:
    """Start a visible Origin window (optionally opening ``project``) and
    attach originpro to it.

    ``op.attach()`` silently starts a new hidden instance when no Origin is
    registered yet, so we wait for the GUI's main window before attaching and
    then check that the instance we got is the visible one.
    """
    cmd = [exe or find_origin_exe()]
    if project:
        cmd.append(str(Path(project).resolve()))
    proc = subprocess.Popen(cmd)

    deadline = time.time() + timeout
    while not _has_main_window(proc.pid):
        if time.time() > deadline:
            raise TimeoutError("Origin window did not appear.")
        if proc.poll() is not None:
            raise RuntimeError("Origin exited during start-up.")
        time.sleep(0.5)
    time.sleep(settle)  # let Origin register itself for COM

    while time.time() < deadline:
        op.attach()
        if op.get_show():
            if project is None or list(op.pages("g")):
                return
        else:
            op.exit()  # attached to a hidden instance it just created
        time.sleep(1.0)
    raise TimeoutError(f"Could not attach to the Origin window within {timeout} s.")


def close(save_as=None) -> None:
    """Optionally save the project, then detach (the Origin window stays open)."""
    if save_as:
        # Unquoted path: `save "path"` with quotes fails silently in LabTalk.
        op.lt_exec(f"save {Path(save_as).resolve()};")
    op.detach()


def kill_embedded_instances() -> None:
    """Kill leftover hidden ``Origin64.exe -Embedding`` processes
    (they keep files locked and waste memory)."""
    ps = ("Get-CimInstance Win32_Process -Filter \"Name='Origin64.exe'\" | "
          "Where-Object { $_.CommandLine -match '-Embedding' } | "
          "ForEach-Object { Stop-Process -Id $_.ProcessId -Force }")
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=False)
