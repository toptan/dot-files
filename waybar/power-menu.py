#!/usr/bin/python3
"""Lock, log out, suspend, reboot or shut down (waybar power button).

Run with --print to list the menu entries without opening the launcher.
"""
import os
import shutil
import subprocess
import sys


def tool(name):
    return shutil.which(name) or os.path.expanduser(f"~/.local/bin/{name}")


def choose(labels):
    return subprocess.run([tool("hyprlauncher"), "--dmenu"], input="\n".join(labels) + "\n",
                          capture_output=True, text=True).stdout.strip()


def end_session(label, then=None):
    """Close apps gracefully and leave Hyprland, then optionally run a command."""
    command = [tool("hyprshutdown"), "--top-label", label]
    if then:
        command += ["--post-cmd", then]
    subprocess.run(command)


ACTIONS = {
    "  Lock": lambda: subprocess.run(["loginctl", "lock-session"]),
    "  Suspend": lambda: subprocess.run(["systemctl", "suspend"]),
    "  Log out": lambda: end_session("Logging out..."),
    "  Reboot": lambda: end_session("Rebooting...", "systemctl reboot"),
    "  Shut down": lambda: end_session("Shutting down...", "systemctl poweroff"),
}
CONFIRM = ("Log out", "Reboot", "Shut down")


def main():
    if "--print" in sys.argv:
        print("\n".join(ACTIONS))
        return
    picked = choose(ACTIONS)
    if picked not in ACTIONS:
        return
    name = picked.split("  ", 1)[1]
    if name in CONFIRM:
        yes = f"Yes, {name.lower()}"
        if choose(["Cancel", yes]) != yes:
            return
    ACTIONS[picked]()


if __name__ == "__main__":
    main()
