#!/usr/bin/python3
"""Connect, disconnect, add and remove Bluetooth devices (waybar right click).

Run with --print to list the menu entries without opening the launcher.
"""
import os
import re
import shutil
import subprocess
import sys

SCAN_SECONDS = 10


def btctl(*args, timeout=30):
    try:
        return subprocess.run(["bluetoothctl", *args], capture_output=True, text=True,
                              timeout=timeout)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(args, 1, "", "timed out")


def notify(message):
    # Does nothing visible unless a notification daemon is running.
    if shutil.which("notify-send"):
        subprocess.Popen(["notify-send", "Bluetooth", message])


def choose(labels):
    launcher = shutil.which("hyprlauncher") or os.path.expanduser("~/.local/bin/hyprlauncher")
    return subprocess.run([launcher, "--dmenu"], input="\n".join(labels) + "\n",
                          capture_output=True, text=True).stdout.strip()


def devices(*kind):
    out = btctl("devices", *kind).stdout
    return dict(re.findall(r"^Device ([0-9A-F:]{17}) (.*)$", out, re.M))


def menu():
    if "Powered: yes" not in btctl("show").stdout:
        return {"Turn Bluetooth on": ("on", None)}
    entries = {}
    paired = devices("Paired")
    connected = devices("Connected")
    for mac, name in sorted(paired.items(), key=lambda d: (d[0] not in connected, d[1].lower())):
        if mac in connected:
            entries[f"● Disconnect {name}  [{mac}]"] = ("disconnect", mac)
        else:
            entries[f"○ Connect {name}  [{mac}]"] = ("connect", mac)
    entries["+ Discover and add a device"] = ("scan", None)
    for mac, name in sorted(paired.items(), key=lambda d: d[1].lower()):
        entries[f"✕ Remove {name}  [{mac}]"] = ("remove", mac)
    entries["Turn Bluetooth off"] = ("off", None)
    return entries


def add_device():
    notify(f"Scanning for {SCAN_SECONDS} seconds...")
    # Discovered devices are forgotten when scanning stops, so keep it running
    # until the device has been picked and paired.
    scan = subprocess.Popen(["bluetoothctl", "--timeout", "90", "scan", "on"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        try:
            scan.wait(timeout=SCAN_SECONDS)
        except subprocess.TimeoutExpired:
            pass
        paired = devices("Paired")
        found = {f"{name}  [{mac}]": mac for mac, name in devices().items()
                 # skip devices that only report their address as a name
                 if mac not in paired and name != mac.replace(":", "-")}
        if not found:
            choose(["No new devices found (is the device in pairing mode?)"])
            return
        mac = found.get(choose(sorted(found, key=str.lower)))
        if not mac:
            return
        # Works for devices that need no PIN (headphones, mice, speakers).
        result = btctl("--agent", "NoInputNoOutput", "pair", mac)
        if result.returncode:
            notify("Pairing failed")
            return
        btctl("trust", mac)
        btctl("connect", mac)
    finally:
        scan.terminate()


def main():
    entries = menu()
    if "--print" in sys.argv:
        print("\n".join(entries))
        return
    action, mac = entries.get(choose(entries), (None, None))
    if action in ("on", "off"):
        result = btctl("power", action)
    elif action in ("connect", "disconnect", "remove"):
        result = btctl(action, mac)
    else:
        if action == "scan":
            add_device()
        return
    if result.returncode:
        notify(f"Could not {action}")


if __name__ == "__main__":
    main()
