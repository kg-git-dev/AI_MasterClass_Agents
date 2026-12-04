"""
STEP 1 - Know your computer
Looks at your memory, processor and graphics chip, works out what kind of computer you have,
and suggests the AI brain that fits it best.

Run it:   Windows:  python step1_check_computer.py
          Mac:      python3 step1_check_computer.py
"""
import os
import platform
import re
import shutil
import subprocess

# The menu. We tested these on the class sample emails (20 judgments each):
MODELS = {
    "llama3.2:1b": {"gb": 1.3, "score": "13/20", "note": "last resort only - makes many mistakes"},
    "llama3.2:3b": {"gb": 2.0, "score": "19/20", "note": "fast and sensible - the class default"},
    "llama3.1:8b": {"gb": 4.9, "score": "20/20", "note": "best judgment - needs a strong computer"},
}


# ============================================================ 1. MEASURE THE COMPUTER
def run(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:
        return ""


def memory_gb():
    """(total, currently free) memory in GB."""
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
            return m.total / 1024**3, m.avail / 1024**3
        if platform.system() == "Darwin":
            total = int(run(["sysctl", "-n", "hw.memsize"]) or 0) / 1024**3
            vm = run(["vm_stat"])
            page = int((re.search(r"page size of (\d+)", vm) or [0, 16384])[1])
            free = sum(int(n) for n in re.findall(r"Pages (?:free|inactive|speculative):\s+(\d+)", vm))
            return total, free * page / 1024**3
        info = dict(line.split(":", 1) for line in open("/proc/meminfo"))
        return int(info["MemTotal"].split()[0]) / 1024**2, int(info["MemAvailable"].split()[0]) / 1024**2
    except Exception:
        return 0.0, 0.0


def processor_name():
    if platform.system() == "Darwin":
        return run(["sysctl", "-n", "machdep.cpu.brand_string"]) or platform.processor()
    if platform.system() == "Windows":
        try:
            import winreg
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0")
            return winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
        except Exception:
            return platform.processor()
    for line in open("/proc/cpuinfo"):
        if line.startswith("model name"):
            return line.split(":", 1)[1].strip()
    return platform.processor()


def graphics_cards():
    """List of (name, memory in GB). Works for NVIDIA, AMD and Intel on Windows; NVIDIA anywhere."""
    cards = []
    if shutil.which("nvidia-smi"):
        for line in run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"]).splitlines():
            name, mb = line.rsplit(",", 1)
            cards.append((name.strip(), float(mb) / 1024))
    if platform.system() == "Windows":
        try:
            import winreg
            base = r"SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}"
            root = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, base)
            for i in range(winreg.QueryInfoKey(root)[0]):
                try:
                    key = winreg.OpenKey(root, winreg.EnumKey(root, i))
                    name = winreg.QueryValueEx(key, "DriverDesc")[0]
                except OSError:
                    continue
                try:
                    size = winreg.QueryValueEx(key, "HardwareInformation.qwMemorySize")[0]
                except OSError:
                    try:
                        size = winreg.QueryValueEx(key, "HardwareInformation.MemorySize")[0]
                        size = int.from_bytes(size, "little") if isinstance(size, bytes) else size
                    except OSError:
                        size = 0
                if not any(name.strip() == c[0] for c in cards):
                    cards.append((name.strip(), (size or 0) / 1024**3))
        except OSError:
            pass
    # keep real graphics chips only (remote-desktop tools also show up as "display adapters")
    real = re.compile(r"nvidia|geforce|quadro|rtx|radeon|amd|intel|arc|iris|adreno|qualcomm", re.I)
    return [c for c in cards if real.search(c[0]) and not re.search(r"remote|mirror|virtual|basic", c[0], re.I)]


def measure():
    total, free = memory_gb()
    system = platform.system()
    machine = platform.machine().lower()
    return {
        "os": {"Darwin": "macOS", "Windows": "Windows"}.get(system, system),
        "arm": machine in ("arm64", "aarch64"),
        "bits64": machine not in ("x86", "i386", "i686"),
        "cpu": processor_name(),
        "cores": os.cpu_count() or 0,
        "ram": round(total, 1),
        "ram_free": round(free, 1),
        "gpus": graphics_cards(),
        "disk": round(shutil.disk_usage(os.path.expanduser("~")).free / 1024**3),
    }


# ============================================================ 2. DECIDE
def recommend(hw):
    """Work out what kind of computer this is and pick a model. Returns a dict."""
    ram = hw["ram"]
    nvidia = max([gb for name, gb in hw["gpus"] if "nvidia" in name.lower()] or [0])
    amd_rx = max([gb for name, gb in hw["gpus"] if re.search(r"radeon.*\brx\b", name.lower())] or [0])
    apple = hw["os"] == "macOS" and hw["arm"]
    notes = []

    if not hw["bits64"]:
        return {"kind": "32-bit Windows", "pick": None, "backup": None, "speed": "",
                "why": "Ollama only works on 64-bit computers.",
                "notes": ["Pair up with a neighbour today, or use the finished app's cloud option at home."]}
    if ram and ram < 4:
        return {"kind": "very low memory", "pick": None, "backup": None, "speed": "",
                "why": f"Only {ram:.0f} GB of memory - too little to run an AI brain comfortably.",
                "notes": ["Pair up with a neighbour today, or use the finished app's cloud option at home."]}

    if nvidia >= 6:
        kind = f"PC with an NVIDIA graphics card ({nvidia:.0f} GB)"
        pick, backup, speed = "llama3.1:8b", "llama3.2:3b", "about 1 second per email"
        why = "the whole medium brain fits on your graphics card, so it runs fast."
    elif nvidia >= 3:
        kind = f"PC with a smaller NVIDIA graphics card ({nvidia:.0f} GB)"
        pick, backup, speed = "llama3.2:3b", "llama3.1:8b", "about 1 second per email"
        why = "the small brain fits entirely on your graphics card. The medium one would spill over and slow down."
    elif apple and ram >= 16:
        kind = f"Apple M-chip Mac with {ram:.0f} GB"
        pick, backup, speed = "llama3.1:8b", "llama3.2:3b", "a few seconds per email"
        why = "M-chips share all their memory with the graphics engine, so a medium brain runs smoothly."
    elif apple:
        kind = f"Apple M-chip Mac with {ram:.0f} GB"
        pick, backup, speed = "llama3.2:3b", None, "a few seconds per email"
        why = "8 GB Macs run the small brain quickly; the medium one would crowd out everything else."
    elif ram >= 6:
        if hw["os"] == "macOS":
            kind = "Intel-based Mac (older model)"
        elif amd_rx >= 4:
            kind = f"PC with an AMD Radeon graphics card ({amd_rx:.0f} GB)"
        elif hw["arm"]:
            kind = "Windows laptop with an ARM chip (e.g. Snapdragon)"
        else:
            kind = "laptop/PC without a dedicated AI-capable graphics card"
        pick, speed = "llama3.2:3b", "about 5-15 seconds per email"
        backup = "llama3.1:8b" if ram >= 16 else None
        why = "without a strong graphics card the processor does all the work, and the small brain stays quick."
        if backup:
            notes.append("Optional upgrade: llama3.1:8b is a bit smarter, but expect about 15-40 seconds per email "
                         "on this computer. Fine for real email, slow for experimenting in class.")
        if amd_rx >= 8:
            notes.append("Bonus: Ollama can use many newer AMD Radeon RX cards, so it may run faster than estimated.")
    else:
        kind = f"low-memory computer ({ram:.0f} GB)"
        pick, backup, speed = "llama3.2:1b", None, "a few seconds per email"
        why = "it's the only brain that fits comfortably. Expect noticeably more wrong calls (13 out of 20 in our tests)."
        notes.append("If you can, close every other program and try llama3.2:3b instead. It's far more reliable.")

    need = MODELS[pick]["gb"]
    if hw["ram_free"] and hw["ram_free"] < need + 1:
        notes.append(f"Only {hw['ram_free']:.0f} GB of memory is free right now. Close browser tabs and other apps "
                     "before running the AI.")
    if hw["disk"] < need + 3:
        notes.append(f"Only {hw['disk']} GB of disk space is free. Free up at least {need + 3:.0f} GB first.")
    return {"kind": kind, "pick": pick, "backup": backup, "speed": speed, "why": why, "notes": notes}


# ============================================================ 3. REPORT
def report(hw, rec):
    gpus = ", ".join(f"{n} ({gb:.0f} GB)" if gb >= 1 else n for n, gb in hw["gpus"]) or "none found"
    print()
    print("=================  YOUR COMPUTER  =================")
    print(f"  System          : {hw['os']}{' (ARM chip)' if hw['arm'] else ''}")
    print(f"  Processor       : {hw['cpu']} ({hw['cores']} cores)")
    print(f"  Memory (RAM)    : {hw['ram']:.0f} GB total, {hw['ram_free']:.0f} GB free right now")
    print(f"  Graphics        : {gpus}")
    print(f"  Free disk space : {hw['disk']} GB")
    print(f"  What that means : {rec['kind']}")
    print()
    print("=================  THE MENU  ======================")
    print("  Brain          Download   Correct in our tests")
    for name, m in MODELS.items():
        print(f"  {name:<14} {m['gb']:>4} GB     {m['score']:<6}  {m['note']}")
    print()
    print("=================  MY SUGGESTION  =================")
    if not rec["pick"]:
        print(f"  {rec['why']}")
    else:
        print(f"  Use  {rec['pick']}  because {rec['why']}")
        print(f"  Expected speed: {rec['speed']}.")
    for note in rec["notes"]:
        print(f"  * {note}")
    if rec["pick"]:
        print()
        print("  NEXT:")
        print(f"   1. In settings.py set     MODEL = \"{rec['pick']}\"")
        print(f"   2. In Step 2 download it:  ollama pull {rec['pick']}")
    print()


if __name__ == "__main__":
    hw = measure()
    report(hw, recommend(hw))
