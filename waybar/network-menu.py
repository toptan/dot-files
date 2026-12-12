#!/usr/bin/python3
"""Connect, disconnect and pick the default connection (waybar right click).

"Default" means the connection NetworkManager prefers when it connects
automatically (highest autoconnect priority).
Run with --print to list the menu entries without opening the launcher.
"""
import os
import shutil
import subprocess
import sys

PRIORITY = "10"
TYPES = {"802-11-wireless": "Wi-Fi", "802-3-ethernet": "Ethernet", "vpn": "VPN", "wireguard": "VPN"}


def nmcli(*args, check=True):
    return subprocess.run(["nmcli", *args], capture_output=True, text=True, check=check)


def connections():
    out = nmcli("-t", "-f", "UUID,TYPE,ACTIVE,AUTOCONNECT-PRIORITY,NAME", "connection", "show").stdout
    for line in out.splitlines():
        uuid, kind, active, priority, name = line.split(":", 4)
        if kind in TYPES:
            name = name.replace("\\:", ":").replace("\\\\", "\\")
            yield {"uuid": uuid, "type": TYPES[kind], "active": active == "yes",
                   "priority": int(priority), "name": name}


def menu(conns):
    entries = {}

    def add(label, action, conn):
        if label in entries:
            label += f" [{conn['uuid'][:8]}]"
        entries[label] = (action, conn)

    for c in sorted(conns, key=lambda c: (not c["active"], -c["priority"], c["name"].lower())):
        dot, verb, action = ("●", "Disconnect", "down") if c["active"] else ("○", "Connect", "up")
        add(f"{dot} {verb} {c['name']} ({c['type']})", action, c)
    top = max((c["priority"] for c in conns), default=0)
    for c in sorted(conns, key=lambda c: c["name"].lower()):
        if c["type"] != "VPN":
            current = " (current)" if top > 0 and c["priority"] == top else ""
            add(f"★ Set as default: {c['name']}{current}", "default", c)
    return entries


def run(action, conn, conns):
    if action in ("up", "down"):
        return nmcli("connection", action, "uuid", conn["uuid"], check=False)
    for other in conns:
        if other["priority"] > 0 and other["uuid"] != conn["uuid"]:
            nmcli("connection", "modify", "uuid", other["uuid"],
                  "connection.autoconnect-priority", "0", check=False)
    return nmcli("connection", "modify", "uuid", conn["uuid"], "connection.autoconnect", "yes",
                 "connection.autoconnect-priority", PRIORITY, check=False)


def main():
    conns = list(connections())
    entries = menu(conns)
    if "--print" in sys.argv:
        print("\n".join(entries))
        return
    launcher = shutil.which("hyprlauncher") or os.path.expanduser("~/.local/bin/hyprlauncher")
    picked = subprocess.run([launcher, "--dmenu"], input="\n".join(entries) + "\n",
                            capture_output=True, text=True).stdout.strip()
    if picked not in entries:
        return
    result = run(*entries[picked], conns)
    if result.returncode and shutil.which("notify-send"):
        subprocess.run(["notify-send", "Network", result.stderr.strip()])


if __name__ == "__main__":
    main()
