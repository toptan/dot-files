#!/usr/bin/python3
"""Title of the focused window on this bar's monitor, for waybar.

Used instead of hyprland/window because that module cannot centre its text in
the free space. Follows Hyprland's event socket, so it only runs on changes.
"""
import json
import os
import socket
import subprocess

MAX_LENGTH = 60
EVENTS = ("activewindow>>", "windowtitle>>", "workspace>>", "focusedmon>>",
          "closewindow>>", "openwindow>>", "movewindow>>", "moveworkspace>>",
          "monitoradded>>", "monitorremoved>>")


def hyprctl(what):
    out = subprocess.run(["hyprctl", "-j", what], capture_output=True, text=True).stdout
    return json.loads(out)


def title():
    monitors = hyprctl("monitors")
    name = os.environ.get("WAYBAR_OUTPUT_NAME")
    monitor = next((m for m in monitors if m["name"] == name), monitors[0])
    workspace_id = monitor["activeWorkspace"]["id"]
    workspace = next((w for w in hyprctl("workspaces") if w["id"] == workspace_id), None)
    if not workspace or not workspace["windows"]:
        return ""
    return workspace["lastwindowtitle"]


def show(last):
    text = title()
    if len(text) > MAX_LENGTH:
        text = text[:MAX_LENGTH - 1] + "…"
    if text != last:
        # A space keeps the module (and so the gap) in place when there is no window.
        print(json.dumps({"text": text or " "}), flush=True)
    return text


def main():
    path = "{}/hypr/{}/.socket2.sock".format(
        os.environ["XDG_RUNTIME_DIR"], os.environ["HYPRLAND_INSTANCE_SIGNATURE"])
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as events:
        events.connect(path)
        last = show(None)
        for line in events.makefile(errors="replace"):
            if line.startswith(EVENTS):
                last = show(last)


if __name__ == "__main__":
    main()
