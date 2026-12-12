Flatpak apps and links: "Open with... No apps available" (openSUSE Tumbleweed, Hyprland)
==========================================================================================

Symptoms
--------
- Clicking "Sign In" in a Flatpak app (for example Slack) shows an "Open with..."
  dialog that says "No apps available" instead of opening the browser.
- After logging in, the browser cannot hand the login back to the app (for
  example slack://...): the same dialog appears again.

Why this happens
----------------
Flatpak apps open links through the desktop portal (xdg-desktop-portal), which
asks GIO which app handles a link type. Two things were missing:

1. No default browser was set: ~/.config/mimeapps.list did not exist.
2. The Flatpak export folders had no mimeinfo.cache, because that file is made
   by update-desktop-database (package desktop-file-utils), which was not
   installed. Without the cache the portal does not know that Slack handles
   slack:// or that Zoom handles zoommtg://.

Check before you start
----------------------
gio mime x-scheme-handler/https      should name your browser as default
gio mime x-scheme-handler/slack      should list Slack under "Registered applications"
ls /var/lib/flatpak/exports/share/applications/mimeinfo.cache

Files
-----
flatpak-mime-cache.sh   builds the cache (step 2), or removes it again
README.txt              these instructions

1. Set the default browser (no sudo)
------------------------------------
Replace com.brave.Browser.desktop with your browser's desktop file name
(ls /var/lib/flatpak/exports/share/applications).

xdg-settings set default-web-browser com.brave.Browser.desktop

This creates ~/.config/mimeapps.list. Check with:
gio mime x-scheme-handler/https

Optional, for the login hand-back (Slack): make Slack the default for slack://
xdg-mime default com.slack.Slack.desktop x-scheme-handler/slack

2. Build the Flatpak mime cache
-------------------------------
sudo sh flatpak-mime-cache.sh

The script installs desktop-file-utils if missing, then runs
update-desktop-database on the system Flatpak folder (and the per-user one, if
it exists).

Check:
grep slack /var/lib/flatpak/exports/share/applications/mimeinfo.cache
(should show x-scheme-handler/slack=com.slack.Slack.desktop;)

3. Undo
-------
sudo sh flatpak-mime-cache.sh undo
xdg-settings can set the browser again; to drop the defaults, delete the lines
you added from ~/.config/mimeapps.list.

Doing it by hand instead of using the script
--------------------------------------------
sudo zypper install desktop-file-utils
sudo update-desktop-database /var/lib/flatpak/exports/share/applications

Notes
-----
- "flatpak repair" does NOT build this cache. Run update-desktop-database
  yourself the first time. Once desktop-file-utils is installed, Flatpak
  refreshes the cache by itself on every install or update of a Flatpak app.
- If a newly installed app's links still do not open, run the update-desktop-
  database command above again.
- Quick workaround without sudo: add the link type to ~/.config/mimeapps.list
  under [Added Associations], for example
      [Added Associations]
      x-scheme-handler/slack=com.slack.Slack.desktop;
  GIO then lists the app as registered even without the cache.
- If the dialog still appears after the fix, restart the portal:
      systemctl --user restart xdg-desktop-portal
  and fully quit and restart the app.
- Check that the portal itself is fine: both xdg-desktop-portal and
  xdg-desktop-portal-gtk should be running, and the portal should see
  XDG_DATA_DIRS with the Flatpak export folders (it does on this machine).
