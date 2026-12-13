openSUSE Tumbleweed + Hyprland setup notes
==========================================

Each subfolder has its own README.txt with full steps, undo and notes. Most also
have a script. This file is the index, the short tips and the package list.


1. Contents
-----------
greetd-tuigreet/   tuigreet login screen that starts Hyprland
hyprlock-pam/      PAM file so hyprlock can unlock; lock keybind
flatpak-links/     Flatpak apps: "Open with... No apps available"
caps-as-ctrl/      Caps Lock as Ctrl (text console and Hyprland)
us-rs-layout/      US + Serbian keyboard, Alt+Shift (console and Hyprland)

Suggested order on a fresh install: packages (section 3), greetd-tuigreet,
hyprlock-pam, flatpak-links, then the keyboard notes.


2. Tips from the subfolders
---------------------------
greetd-tuigreet  (sudo sh greetd-tuigreet.sh [undo])
- greetd does not start at boot while the default target is multi-user.target.
  Fix: sudo systemctl set-default graphical.target
- Shutdown/reboot failing with "os error 2": use
  --power-shutdown 'systemctl poweroff' --power-reboot 'systemctl reboot'
- --background matrix (colours: --matrix-colors); F4 switches the animation.
- --remember and --remember-session keep the last user and session.
- Do not "systemctl start greetd" from inside Hyprland. If the login screen is
  missing: Ctrl+Alt+F3, log in, run the script with "undo".

hyprlock-pam  (sudo sh hyprlock-pam.sh [undo])
- PAM only reads /etc/pam.d/. A source-built hyprlock puts its file elsewhere,
  so without this step the screen locks but cannot be unlocked.
- Keep a way in while testing: Ctrl+Alt+F3, log in, pkill hyprlock
- Super+L locks, and only does so once /etc/pam.d/hyprlock exists.
- hypridle locks after 5 minutes and needs the same PAM file.
- Undo this first if you later install the hyprlock package.

flatpak-links  (sudo sh flatpak-mime-cache.sh [undo])
- Set a default browser:  xdg-settings set default-web-browser com.brave.Browser.desktop
- Slack login hand-back:  xdg-mime default com.slack.Slack.desktop x-scheme-handler/slack
- The portal needs mimeinfo.cache (package desktop-file-utils);
  "flatpak repair" does not build it.
- Still failing: systemctl --user restart xdg-desktop-portal, restart the app.

caps-as-ctrl  (sudo sh caps-ctrl.sh [undo])
- XKBOPTIONS in /etc/vconsole.conf does not change the text console; it needs
  its own keymap. Caps Lock is keycode 58.
- Try it first, with Caps Lock off.
- For the disk password prompt too: sudo dracut -f

us-rs-layout  (sudo sh us-rs.sh [undo])
- The console loads one keymap, so both layouts go in one file (ckbcomp).
- Serbian Latin is QWERTZ; variant "latinyz" keeps Y and Z as on US.
- Undo this before running the caps-as-ctrl script.
- The Hyprland example there has two layouts. This machine uses three:
      kb_layout  = "us,rs,rs",
      kb_variant = ",,latin",
      kb_options = "grp:alt_shift_toggle,ctrl:nocaps",


3. Required packages
--------------------
3.1 Desktop (zypper)

sudo zypper install hyprland hyprland-guiutils hyprpaper hypridle hyprsunset \
    hyprpolkitagent hyprshot waybar alacritty \
    xdg-desktop-portal-hyprland xdg-desktop-portal-gtk polkit \
    grim slurp jq wl-clipboard libnotify-tools \
    NetworkManager NetworkManager-tui bluez \
    pipewire-pulseaudio pulseaudio-utils wireplumber brightnessctl \
    python313-gobject procps adwaita-icon-theme

sudo systemctl enable --now bluetooth

3.2 For the subfolder notes

sudo zypper install greetd tuigreet flatpak desktop-file-utils console-setup \
    tmux

3.3 Flatpak apps

flatpak install flathub com.brave.Browser com.slack.Slack us.zoom.Zoom

3.4 Optional: used by default keybinds, not installed on this machine

playerctl (media keys), dolphin (Super+E file manager)

3.5 Built from source (hyprlauncher, hyprlock, hyprshutdown)

Build tools:
sudo zypper install git cmake ninja gcc-c++

Libraries for all three:
sudo zypper install hyprtoolkit-devel hyprutils-devel \
    hyprlang-devel hyprwire-devel hyprgraphics-devel hyprwayland-scanner \
    libpixman-1-0-devel libdrm-devel libicu-devel fontconfig-devel \
    libqalculate-devel libxkbcommon-devel wayland-devel wayland-protocols-devel \
    Mesa-libEGL-devel Mesa-libGLESv2-devel libgbm-devel cairo-devel pango-devel \
    sdbus-cpp-devel pam-devel

Build and install to ~/.local (repeat for each project):
git clone --depth 1 https://github.com/hyprwm/hyprlauncher.git
cd hyprlauncher
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release \
      -DCMAKE_INSTALL_PREFIX="$HOME/.local"
cmake --build build
cmake --install build

- hyprlock is also a Tumbleweed package (sudo zypper install hyprlock), which is
  simpler than building it.
- hyprshutdown downloads its "glaze" dependency during the build.
- Source builds are not updated by zypper.

3.6 Font (not in the repos)

Iosevka Nerd Font: download Iosevka.tar.xz and SHA-256.txt from
https://github.com/ryanoasis/nerd-fonts/releases/latest, check the sum, then:
mkdir -p ~/.local/share/fonts/IosevkaNerdFont
tar -xf Iosevka.tar.xz -C ~/.local/share/fonts/IosevkaNerdFont \
    --wildcards 'IosevkaNerdFont-*.ttf'
fc-cache -f


4. Link the configuration on a new machine
------------------------------------------
The configs are kept in this repo; ~/.config holds symlinks to them:
alacritty, hypr, tmux, waybar. Put the repo at
~/Documents/Linux/dot-files, then run:

repo="$HOME/Documents/Linux/dot-files"
mkdir -p "$HOME/.config"
for d in alacritty hypr tmux waybar; do
    target="$HOME/.config/$d"
    # keep an existing real directory as a backup instead of linking inside it
    if [ -e "$target" ] && [ ! -L "$target" ]; then
        mv "$target" "$target.bak.$(date +%Y%m%d-%H%M%S)"
    fi
    ln -sfn "$repo/$d" "$target"
done

Check:  ls -l ~/.config | grep dot-files

Do this before the first Hyprland or waybar start, or log out and in afterwards.
Undo: rm ~/.config/NAME (removes only the link) and move the backup back.

Not in the repo: the Midnight Commander settings (choose the skin
modarin256-defbg in mc), ~/.config/mimeapps.list (recreate it with the commands in
flatpak-links), the fonts and the source builds (section 3).

Machine-specific values to check: monitor names eDP-1 and DP-3 (monitors.lua,
hyprpaper.conf) and the CPU temperature sensor path (waybar config.jsonc).


5. Other tips
-------------
- Check the Hyprland config: hyprctl reload && hyprctl configerrors
- Autostart commands only run at login, not on reload.
- hyprlauncher, hyprlock and hyprshutdown need ~/.local/bin in Hyprland's PATH.
- Screenshots: PrtSc selection, Alt+PrtSc window, Ctrl+PrtSc active window,
  Shift+PrtSc monitor under the cursor; saved in ~/Pictures/Screenshots.
- Scripts that start wl-copy can hang a pipe (for example "hyprshot ... | tail");
  redirect their output to a file.


6. tmux tips
------------
- New windows and panes open in the current pane's directory. In tmux.conf:
      bind c new-window -c "#{pane_current_path}"
      bind '"' split-window -c "#{pane_current_path}"
      bind % split-window -h -c "#{pane_current_path}"
- The pop-up menus (right click, prefix < and >) are built into tmux. Instead of
  copying them, menu-cwd.py adds -c to their entries on load:
      run-shell -b "~/.config/tmux/menu-cwd.py"
  "New Session" is left unchanged.
- From a shell prompt use: tmux new-window -c "$PWD"
- Reload: tmux source-file ~/.config/tmux/tmux.conf
- Colours follow mc's modarin256-defbg skin
  (/usr/share/mc/skins/modarin256-defbg.ini): status bar colour236 (mc button
  bar), active window label colour214 on colour238 (F-key numbers).
- Test config changes on a separate server, so the running one is not touched:
      tmux -L test -f ~/.config/tmux/tmux.conf new-session -d
      tmux -L test list-keys
      tmux -L test kill-server
