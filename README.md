# dot-files

My daily driver configuration: openSUSE Tumbleweed with Hyprland.

| Directory   | Contents |
|-------------|----------|
| `hypr/`     | Hyprland (split into Lua modules), hyprpaper, hypridle, hyprlock, hyprsunset, theme, scripts and wallpaper |
| `waybar/`   | Bar, style and menu scripts (audio, network, Bluetooth, power) |
| `alacritty/`| Terminal |
| `tmux/`     | tmux, coloured to match Midnight Commander |
| `setup/`    | System setup notes and scripts (login screen, lock screen, keyboard, Flatpak links) |

## Setting up a new machine

The full package list and commands are in [`setup/README.txt`](setup/README.txt).

1. Clone this repo to `~/Documents/Linux/dot-files`.
2. Install the packages, the Iosevka Nerd Font and the source builds (section 3).
3. Symlink the configs into `~/.config` (section 4).
4. Run the system setup steps from the `setup/` subfolders: greetd login screen,
   hyprlock PAM file, Flatpak link handling, keyboard layouts.
5. Adjust what depends on the machine:
   - monitor names (`hypr/modules/monitors.lua`, `hypr/hyprpaper.conf`)
   - the CPU temperature sensor path in `waybar/config.jsonc`
6. Log out and back in, so that autostart programs run.

## Tips

- After editing Hyprland config: `hyprctl reload && hyprctl configerrors`
- The scripts in `setup/` accept `undo`. Read the README next to each one first.
- Keep a text console (Ctrl+Alt+F3) in mind when changing the login or lock screen.
- Midnight Commander settings are not tracked; pick the skin `modarin256-defbg`
  (the tmux colours are based on it).
- `~/.local/bin` must be in Hyprland's `PATH` for the source-built tools.
