#!/usr/bin/python3
"""A small notification daemon: popups through `hyprctl notify`, plus history.

  hypr-notifyd.py daemon      run the daemon (org.freedesktop.Notifications)
  hypr-notifyd.py list        show the history
  hypr-notifyd.py open ID     go to the app that sent it, then remove it
  hypr-notifyd.py clear ID    remove one notification from the history
  hypr-notifyd.py clear-all   empty the history
  hypr-notifyd.py status      JSON for the waybar module
  hypr-notifyd.py menu        open or clear notifications with hyprlauncher
"""
import html
import json
import os
import re
import shutil
import subprocess
import sys
import time

from gi.repository import Gio, GLib

NAME = "org.freedesktop.Notifications"
PATH = "/org/freedesktop/Notifications"
CONTROL = "local.HyprNotify"  # our own interface, used by the commands above
HISTORY = os.path.join(os.environ.get("XDG_STATE_HOME") or os.path.expanduser("~/.local/state"),
                       "hypr-notifyd", "history.json")
MAX_HISTORY = 100
DEFAULT_MS = 5000
CRITICAL_MS = 15000
# Hyprland theme colours, one per urgency: low, normal, critical
COLORS = {0: "rgb(8a63f0)", 1: "rgb(2ad4f5)", 2: "rgb(ff6633)"}
FONT_SIZE = 16
WAYBAR_SIGNAL = 8  # must match "signal" of custom/notifications in waybar

INTERFACES = f"""
<node>
  <interface name="{NAME}">
    <method name="GetCapabilities"><arg type="as" direction="out"/></method>
    <method name="Notify">
      <arg type="s" direction="in"/><arg type="u" direction="in"/>
      <arg type="s" direction="in"/><arg type="s" direction="in"/>
      <arg type="s" direction="in"/><arg type="as" direction="in"/>
      <arg type="a{{sv}}" direction="in"/><arg type="i" direction="in"/>
      <arg type="u" direction="out"/>
    </method>
    <method name="CloseNotification"><arg type="u" direction="in"/></method>
    <method name="GetServerInformation">
      <arg type="s" direction="out"/><arg type="s" direction="out"/>
      <arg type="s" direction="out"/><arg type="s" direction="out"/>
    </method>
    <signal name="NotificationClosed"><arg type="u"/><arg type="u"/></signal>
    <signal name="ActionInvoked"><arg type="u"/><arg type="s"/></signal>
  </interface>
  <interface name="{CONTROL}">
    <method name="Open"><arg type="u" direction="in"/><arg type="s" direction="out"/></method>
    <method name="Clear"><arg type="u" direction="in"/><arg type="b" direction="out"/></method>
    <method name="ClearAll"><arg type="u" direction="out"/></method>
  </interface>
</node>
"""


def plain(text):
    """Strip the markup some apps send and put the text on one line."""
    return " ".join(html.unescape(re.sub(r"<[^>]*>", "", text)).split())


def shorten(text, length):
    return text if len(text) <= length else text[: length - 1] + "…"


def line(entry):
    title = f"{entry['app']}: {entry['summary']}" if entry["app"] else entry["summary"]
    return f"{title} — {entry['body']}" if entry["body"] else title


def load():
    try:
        with open(HISTORY) as f:
            return json.load(f)
    except (OSError, ValueError):
        return []


def find_window(names):
    """Address of the most recently focused window that belongs to one of names."""
    out = subprocess.run(["hyprctl", "-j", "clients"], capture_output=True, text=True).stdout
    wanted = {n.lower() for n in names} | {n.lower().rsplit(".", 1)[-1] for n in names}
    for window in sorted(json.loads(out or "[]"), key=lambda w: w["focusHistoryID"]):
        classes = {window["class"].lower(), window["initialClass"].lower()}
        classes |= {c.rsplit(".", 1)[-1] for c in classes}
        if wanted & (classes - {""}):
            return window["address"]
    return None


def find_app(names):
    """The installed application matching one of names, or None."""
    wanted = [n.lower() for n in names]
    for info in Gio.AppInfo.get_all():
        ident = (info.get_id() or "").lower().removesuffix(".desktop")
        keys = {ident, ident.rsplit(".", 1)[-1], info.get_name().lower()}
        if any(n in keys for n in wanted):
            return info
    return None


class Daemon:
    def __init__(self):
        self.history = load()
        self.next_id = max((e["id"] for e in self.history), default=0) + 1
        self.bus = None
        # Apps only understand their notification ids while this daemon runs.
        self.session = f"{os.getpid()}-{time.time_ns()}"

    def save(self):
        self.history = self.history[-MAX_HISTORY:]
        os.makedirs(os.path.dirname(HISTORY), mode=0o700, exist_ok=True)
        temp = HISTORY + ".tmp"
        # Notifications can be private: readable by the owner only.
        with open(os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f:
            json.dump(self.history, f, ensure_ascii=False, indent=1)
        os.replace(temp, HISTORY)
        subprocess.run(["pkill", f"-RTMIN+{WAYBAR_SIGNAL}", "-x", "waybar"])

    def closed(self, ident, reason):
        self.bus.emit_signal(None, PATH, NAME, "NotificationClosed",
                             GLib.Variant("(uu)", (ident, reason)))

    def notify(self, app, replaces, _icon, summary, body, actions, hints, timeout):
        ident = replaces or self.next_id
        if not replaces:
            self.next_id += 1
        critical = hints.get("urgency") == 2
        entry = {"id": ident, "time": int(time.time()), "app": plain(app),
                 "summary": plain(summary), "body": plain(body), "critical": critical,
                 "desktop": hints.get("desktop-entry", ""),
                 "action": self.session if "default" in actions[::2] else None}
        self.history = [e for e in self.history if e["id"] != ident]
        if not hints.get("transient"):
            self.history.append(entry)
        self.save()

        duration = timeout if timeout > 0 else CRITICAL_MS if critical else DEFAULT_MS
        icon, color = "3" if critical else "1", COLORS.get(hints.get("urgency"), COLORS[1])
        subprocess.Popen(["hyprctl", "notify", icon, str(min(duration, 60000)), color,
                          f"fontsize:{FONT_SIZE} {shorten(line(entry), 200)}"], stdout=subprocess.DEVNULL)
        return ident

    def open(self, ident):
        """Go to the sender. Returns an error message, or "" on success."""
        entry = next((e for e in self.history if e["id"] == ident), None)
        if not entry:
            return f"no notification with id {ident}"
        # Let the app jump to the exact message or tab, if it offered to.
        invoked = entry.get("action") == self.session
        if invoked:
            self.bus.emit_signal(None, PATH, NAME, "ActionInvoked",
                                 GLib.Variant("(us)", (ident, "default")))
        names = [n for n in (entry.get("desktop"), entry["app"]) if n]
        window = find_window(names)
        if window:
            subprocess.run(["hyprctl", "dispatch",
                            f'hl.dsp.focus({{ window = "address:{window}" }})'],
                           stdout=subprocess.DEVNULL)
        else:
            app = find_app(names)
            if app:
                app.launch([], None)
            elif not invoked:
                return f"no application found for {entry['app'] or 'this notification'}"
        self.clear(ident)
        return ""

    def clear(self, ident):
        kept = [e for e in self.history if e["id"] != ident]
        if len(kept) == len(self.history):
            return False
        self.history = kept
        self.save()
        self.closed(ident, 2)  # dismissed by the user
        return True

    def clear_all(self):
        idents = [e["id"] for e in self.history]
        self.history = []
        self.save()
        for ident in idents:
            self.closed(ident, 2)
        return len(idents)

    def call(self, _bus, _sender, _path, _interface, method, parameters, invocation):
        args = parameters.unpack()
        result = None
        if method == "Notify":
            result = GLib.Variant("(u)", (self.notify(*args),))
        elif method == "GetCapabilities":
            result = GLib.Variant("(as)", (["actions", "body", "persistence"],))
        elif method == "GetServerInformation":
            result = GLib.Variant("(ssss)", ("hypr-notifyd", "local", "1.0", "1.2"))
        elif method == "CloseNotification":
            # The app withdraws the popup; the history entry stays until cleared.
            self.closed(args[0], 3)
        elif method == "Open":
            result = GLib.Variant("(s)", (self.open(args[0]),))
        elif method == "Clear":
            result = GLib.Variant("(b)", (self.clear(args[0]),))
        elif method == "ClearAll":
            result = GLib.Variant("(u)", (self.clear_all(),))
        invocation.return_value(result)

    def run(self):
        loop = GLib.MainLoop()
        self.bus = Gio.bus_get_sync(Gio.BusType.SESSION)
        for interface in Gio.DBusNodeInfo.new_for_xml(INTERFACES).interfaces:
            self.bus.register_object(PATH, interface, self.call, None, None)

        def lost(*_):
            print("another notification daemon owns " + NAME, file=sys.stderr)
            loop.quit()

        Gio.bus_own_name_on_connection(self.bus, NAME, Gio.BusNameOwnerFlags.NONE, None, lost)
        loop.run()


def control(method, parameters=None):
    bus = Gio.bus_get_sync(Gio.BusType.SESSION)
    try:
        return bus.call_sync(NAME, PATH, CONTROL, method, parameters, None,
                             Gio.DBusCallFlags.NO_AUTO_START, 5000, None).unpack()[0]
    except GLib.Error as error:
        sys.exit(f"is the daemon running? {error.message}")


def clear(ident):
    return control("Clear", GLib.Variant("(u)", (ident,)))


def status():
    history = load()
    recent = [shorten(line(e), 80) for e in reversed(history[-5:])]
    print(json.dumps({
        "text": f" {len(history)}" if history else "",
        "class": "unread" if history else "empty",
        # waybar reads the tooltip as markup
        "tooltip": html.escape("\n".join(recent) or "No notifications", quote=False),
    }))


def choose(labels):
    launcher = shutil.which("hyprlauncher") or os.path.expanduser("~/.local/bin/hyprlauncher")
    return subprocess.run([launcher, "--dmenu"], input="\n".join(labels) + "\n",
                          capture_output=True, text=True).stdout.strip()


def labelled(history):
    """Menu label -> id, newest first."""
    entries = {}
    for e in reversed(history):
        when = time.strftime("%H:%M", time.localtime(e["time"]))
        entries[f"#{e['id']}  {when}  {shorten(line(e), 90)}"] = e["id"]
    return entries


def open_entry(ident):
    return control("Open", GLib.Variant("(u)", (ident,)))


def clear_menu():
    while history := load():
        entries = labelled(history)
        picked = choose(["← Back", *entries])
        if picked not in entries:
            return picked == "← Back"
        clear(entries[picked])
    return False


def menu():
    while history := load():
        entries = labelled(history)
        remove_one = "− Remove single notifications…"
        clear_all = f"✕ Clear all ({len(history)})"
        picked = choose([*entries, remove_one, clear_all])
        if picked == remove_one:
            if clear_menu():
                continue
        elif picked == clear_all:
            control("ClearAll")
        elif picked in entries:
            error = open_entry(entries[picked])
            if error:
                subprocess.run(["hyprctl", "notify", "0", "4000", COLORS[2],
                                f"fontsize:{FONT_SIZE} {error}"], stdout=subprocess.DEVNULL)
        return


def main():
    command, *rest = sys.argv[1:] or ["list"]
    if command == "daemon":
        Daemon().run()
    elif command == "list":
        for e in load():
            when = time.strftime("%d.%m. %H:%M", time.localtime(e["time"]))
            print(f"{e['id']:>4}  {when}  {line(e)}")
    elif command == "open" and len(rest) == 1 and rest[0].isdigit():
        if error := open_entry(int(rest[0])):
            sys.exit(error)
    elif command == "clear" and len(rest) == 1 and rest[0].isdigit():
        if not clear(int(rest[0])):
            sys.exit(f"no notification with id {rest[0]}")
    elif command == "clear-all":
        print(f"cleared {control('ClearAll')}")
    elif command == "status":
        status()
    elif command == "menu":
        menu()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
