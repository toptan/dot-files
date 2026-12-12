#!/usr/bin/python3
"""Pick the default audio output or input with hyprlauncher (waybar right click).

Usage: audio-menu.py sink|source [--print]
"""
import json
import os
import shutil
import subprocess
import sys


def pactl(*args):
    return subprocess.run(["pactl", *args], capture_output=True, text=True, check=True).stdout


def available(device):
    # Hide devices with nothing plugged in (for example unused HDMI or jack ports).
    ports = device.get("ports") or []
    return not ports or any(p.get("availability") != "not available" for p in ports)


kind = sys.argv[1] if len(sys.argv) > 1 else "sink"
if kind not in ("sink", "source"):
    sys.exit(__doc__)

default = pactl(f"get-default-{kind}").strip()
choices = {}
for device in json.loads(pactl("-f", "json", "list", f"{kind}s")):
    # "monitor" sources only record what an output is playing.
    if available(device) and not device["name"].endswith(".monitor"):
        mark = "● " if device["name"] == default else "○ "
        choices[mark + device["description"]] = device["name"]

if "--print" in sys.argv:
    print("\n".join(choices))
    sys.exit()

launcher = shutil.which("hyprlauncher") or os.path.expanduser("~/.local/bin/hyprlauncher")
picked = subprocess.run(
    [launcher, "--dmenu"], input="\n".join(choices) + "\n", capture_output=True, text=True
).stdout.strip()

if picked in choices:
    pactl(f"set-default-{kind}", choices[picked])
