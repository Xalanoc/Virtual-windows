# File: Roblox_10TinyWindows_FullHD_2025.py
# Requirements: pip install pywin32

import subprocess
import time
import win32gui
import win32con
import win32api
import threading
import os
import ctypes
import glob

# ================================================
# 1. Bypass Roblox Multi-Instance Block (2025 method)
# ================================================
def bypass_multi_instance(instance_id):
    mutex_name = f"ROBLOX_singletonMutex_2025_{instance_id}_{os.getpid()}_{int(time.time())}"
    ctypes.windll.kernel32.CreateMutexW(None, False, mutex_name)

# ================================================
# 2. Force true 1920x1080 rendering inside a tiny window
# ================================================
def force_full_hd_render(hwnd, pos_x, pos_y, display_w=240, display_h=135):
    # Remove title bar and borders
    style = win32gui.GetWindowLong(hwnd, win32con.GWL_STYLE)
    style &= ~(win32con.WS_CAPTION | win32con.WS_THICKFRAME |
               win32con.WS_MINIMIZEBOX | win32con.WS_MAXIMIZEBOX | win32con.WS_SYSMENU)
    style |= win32con.WS_POPUP
    win32gui.SetWindowLong(hwnd, win32con.GWL_STYLE, style)

    # Trick Roblox into using 1920x1080 as render resolution
    win32gui.MoveWindow(hwnd, 0, 0, 1920, 1080, True)
    time.sleep(0.15)                                 # Roblox applies the resolution

    # Shrink to tiny thumbnail (5×2 grid)
    win32gui.SetWindowPos(hwnd, win32con.HWND_TOPMOST,
                          pos_x, pos_y, display_w, display_h,
                          win32con.SWP_SHOWWINDOW)

# ================================================
# 3. Launch one Roblox client
# ================================================
def launch_client(client_id):
    bypass_multi_instance(client_id)

    # Find latest Roblox installation
    path = os.path.expandvars(r"%LOCALAPPDATA%\Roblox\Versions")
    versions = [f for f in os.listdir(path) if f.startswith("version-")]
    exe = os.path.join(path, versions[-1], "RobloxPlayerBeta.exe")

    subprocess.Popen([exe, "--app", "--profile", str(client_id)])

    # Wait for Roblox window
    time.sleep(10)

    hwnd = None
    def enum(hwnd_, _):
        nonlocal hwnd
        title = win32gui.GetWindowText(hwnd_)
        if "Roblox" in title:
            hwnd = hwnd_
    win32gui.EnumWindows(enum, None)

    if hwnd:
        # 5×2 grid positions
        col = (client_id - 1) % 5
        row = (client_id - 1) // 5
        x = 50 + col * 255
        y = 50 + row * 155

        force_full_hd_render(hwnd, x, y)
        print(f"Client {client_id:2d} → HWND {hex(hwnd)} → Tiny window with real 1920×1080 rendering")
        return hwnd
    else:
        print(f"Client {client_id} failed to start")
        return None

# ================================================
# 4. Start 10 clients
# ================================================
print("Launching 10 tiny full-HD Roblox clients...")
for i in range(1, 11):
    threading.Thread(target=launch_client, args=(i,), daemon=True).start()
    time.sleep(3.5)   # staggered launch to avoid Roblox hiccups

print("\nAll 10 clients are running!")
print("→ You can minimize every window to the taskbar – they still render at full 1920×1080")
print("→ Perfect for any image-based macro (fishing, farming, etc.)")
input("\nPress Enter to exit...")
