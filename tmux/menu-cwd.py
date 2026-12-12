#!/usr/bin/python3
"""Make "new window/pane" entries in tmux's pop-up menus keep the current directory.

The menus are built into tmux, so instead of copying them into tmux.conf this
reads the current bindings, adds -c to those entries and loads them back.
Safe to run again: entries that already have -c no longer match.
"""
import re
import subprocess
import sys

tmux = ["tmux", *sys.argv[1:]]  # extra arguments select another server (-L name)
ENTRY = re.compile(r"\{( ?)(new-window|split-window|new-pane)((?: -[ahv])?)(?= ?[;}])")


def add_cwd(match):
    space, command, flags = match.groups()
    # "{new-window}" without a space sits in a run-shell -C string, which expands
    # formats once itself, so the "#" has to be doubled there.
    path = "\"#{pane_current_path}\"" if space else "'##{pane_current_path}'"
    return f"{{{space}{command}{flags} -c {path}"


keys = subprocess.run([*tmux, "list-keys"], capture_output=True, text=True, check=True).stdout
changed = [ENTRY.sub(add_cwd, line) for line in keys.splitlines()
           if "display-menu" in line and ENTRY.search(line)]
if changed:
    subprocess.run([*tmux, "source-file", "-"], input="\n".join(changed) + "\n",
                   text=True, check=True)
