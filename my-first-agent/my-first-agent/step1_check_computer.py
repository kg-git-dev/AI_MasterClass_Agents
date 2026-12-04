"""
STEP 1 - Know your computer
Looks at your memory (RAM) and graphics chip, then suggests which AI brain fits.

Run it:   Windows:  python step1_check_computer.py
          Mac:      python3 step1_check_computer.py
"""
import os
import platform
import shutil
import subprocess


def memory_gb():
    """How much RAM this computer has, in GB."""
    try:
        if platform.system() == "Windows":
            import ctypes

            class Mem(ctypes.Structure):
                _fields_ = [("len", ctypes.c_ulong), ("load", ctypes.c_ulong),
                            ("total", ctypes.c_ulonglong), ("avail", ctypes.c_ulonglong),
                            ("a", ctypes.c_ulonglong), ("b", ctypes.c_ulonglong),
                            ("c", ctypes.c_ulonglong), ("d", ctypes.c_ulonglong), ("e", ctypes.c_ulonglong)]
            m = Mem()
            m.len = ctypes.sizeof(Mem)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            return round(m.total / 1024**3)
        if platform.system() == "Darwin":
            out = subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True)
            return round(int(out.stdout) / 1024**3)
        with open("/proc/meminfo") as f:
            return round(int(f.readline().split()[1]) / 1024**2)
    except Exception:
        return 0


def nvidia_gb():
    """Memory on an NVIDIA graphics card (0 if there isn't one)."""
    if not shutil.which("nvidia-smi"):
        return 0
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=memory.total", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=10)
        return round(max(float(x) for x in out.stdout.split()) / 1024)
    except Exception:
        return 0


ram = memory_gb()
gpu = nvidia_gb()
apple = platform.system() == "Darwin" and platform.machine() == "arm64"
disk = round(shutil.disk_usage(os.path.expanduser("~")).free / 1024**3)

print()
print("=================  YOUR COMPUTER  =================")
print(f"  System          : {platform.system()} ({platform.machine()})")
print(f"  Processor cores : {os.cpu_count()}")
print(f"  Memory (RAM)    : {ram} GB")
print(f"  NVIDIA graphics : {str(gpu) + ' GB' if gpu else 'none'}")
print(f"  Apple M-chip    : {'yes' if apple else 'no'}")
print(f"  Free disk space : {disk} GB")

# ---- The decision. Read it like a recipe: the first line that matches wins.
if gpu >= 10 or (apple and ram >= 32):
    pick, why = "gemma3:12b", "you have plenty of fast AI-friendly memory."
elif gpu >= 6 or (apple and ram >= 16) or ram >= 16:
    pick, why = "llama3.1:8b", "you have 16 GB or a graphics chip that can carry a medium brain."
elif ram >= 8:
    pick, why = "llama3.2:3b", "8 GB is the sweet spot for a small, quick brain."
else:
    pick, why = "llama3.2:1b", "with under 8 GB, the tiny brain keeps your computer responsive."

print()
print("=================  THE MENU  ======================")
print("  Brain          Size on disk   Needs about")
print("  llama3.2:1b      1.3 GB       4 GB RAM     tiny   - fast, makes more mistakes")
print("  llama3.2:3b      2.0 GB       8 GB RAM     small  - good balance (class default)")
print("  llama3.1:8b      4.9 GB      16 GB RAM     medium - noticeably smarter")
print("  gemma3:12b       8.1 GB      32 GB RAM     large  - best judgment, needs a strong machine")
print()
print("=================  MY SUGGESTION  =================")
print(f"  Use  {pick}  because {why}")
print()
print("  NEXT: open settings.py and set   MODEL = \"" + pick + "\"")
if disk and disk < 10:
    print(f"  WARNING: only {disk} GB free disk space. Free some space or pick a smaller brain.")
print()
