tuigreet as the greetd login screen, starting Hyprland (openSUSE Tumbleweed)
============================================================================

What this does
--------------
greetd is a minimal login manager; tuigreet is a text-mode greeter for it.
After you log in, greetd runs start-hyprland. The default greetd config on
openSUSE starts a sway-based greeter instead, so it has to be changed.

Before you start
----------------
sudo zypper install greetd tuigreet

Check that these exist:
  ls /usr/share/wayland-sessions/hyprland.desktop
  command -v start-hyprland
  id greeter                     (user created by the greetd package)

Files
-----
greetd-tuigreet.sh   makes the change permanent, or undoes it
README.txt           these instructions

1. Apply
--------
sudo sh greetd-tuigreet.sh

Running it again after editing the script just rewrites the config; the first
backup is kept. A new config is used the next time greetd starts the greeter
(after logging out or rebooting).

The script saves /etc/greetd/config.toml as /etc/greetd/config.toml.before-tuigreet,
writes the new config, runs "systemctl enable greetd" and, if the default boot
target is multi-user.target, switches it to graphical.target (see Notes). It
does not start greetd, so nothing changes until the next boot.

2. Undo
-------
sudo sh greetd-tuigreet.sh undo

This restores the old config.toml, disables greetd and puts the previous
default target back.

Doing it by hand instead of using the script
--------------------------------------------
sudoedit /etc/greetd/config.toml

Replace the [default_session] section, and set the VT, so the file reads:

    [terminal]
    vt = 1

    [default_session]
    command = "tuigreet --time --remember --remember-session --asterisks --background matrix --matrix-colors '#d8f6ff,#2ad4f5,#8a63f0' --power-shutdown 'systemctl poweroff' --power-reboot 'systemctl reboot' --cmd start-hyprland"
    user = "greeter"

Then:

    sudo systemctl enable greetd
    sudo systemctl set-default graphical.target

Undo by hand: put the old config back and run: sudo systemctl disable greetd
(and, if it was multi-user before: sudo systemctl set-default multi-user.target)

Options
-------
- --cmd start-hyprland     session started after login.
- To choose the session from a menu instead, drop --cmd and use:
      --sessions /usr/share/wayland-sessions
- --background matrix      falling "digital rain" behind the login form.
  Other values: doom, none. F4 switches the animation while the greeter runs.
  --matrix-colors HEAD,BRIGHT,DIM is set to the Hyprland theme (pale cyan head,
  cyan body, violet tail). Default is green: remove the option to go back.
  Other tuning: --matrix-length MIN,MAX
  --matrix-speed MIN,MAX  --background-fps N
- --power-shutdown / --power-reboot   commands behind the F12 power menu.
  tuigreet's default is "shutdown -h now" / "shutdown -r now", which fails with
  "os error 2" here: the greeter user has no "shutdown" in its PATH (on
  openSUSE it is only /usr/sbin/shutdown, a link to systemctl). Using
  systemctl directly avoids that.
- --remember / --remember-session   remember the last user and session.
- Colours: add e.g.
      --theme 'border=magenta;text=cyan;prompt=green;time=blue;action=blue;button=yellow;container=black;input=red'
- tuigreet --help lists everything else.

Notes
-----
- greetd does not start at boot while the default target is multi-user.target:
  "enable" only creates the display-manager.service alias, and that is started
  by graphical.target. Check with: systemctl get-default
  Fix: sudo systemctl set-default graphical.target
- Do not run "sudo systemctl start greetd" from inside your Hyprland session;
  it takes over the console. Reboot, or run it from a text console (Ctrl+Alt+F3).
- If the system already has another display manager enabled, disable it first:
      sudo systemctl disable display-manager
  On the machine this was written for, none was enabled.
- If the login screen does not appear, switch to a text console
  (Ctrl+Alt+F3), log in, and run: sudo sh greetd-tuigreet.sh undo
- This was not tested by booting; it was written from the installed package
  files and tuigreet's options.
