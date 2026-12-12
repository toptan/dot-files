#!/bin/sh
# Use tuigreet as the greetd login screen and start Hyprland after login.
# Usage: sudo sh greetd-tuigreet.sh        apply
#        sudo sh greetd-tuigreet.sh undo   restore the previous greetd config
set -eu

conf=/etc/greetd/config.toml
backup=$conf.before-tuigreet
target_backup=/etc/greetd/default-target.before-tuigreet

die() { echo "Error: $*" >&2; exit 1; }

[ "$(id -u)" -eq 0 ] || die "run with sudo"

case "${1:-}" in
    '')
        command -v greetd >/dev/null || die "greetd is not installed (sudo zypper install greetd)"
        command -v tuigreet >/dev/null || die "tuigreet is not installed (sudo zypper install tuigreet)"
        command -v start-hyprland >/dev/null || die "start-hyprland not found; is Hyprland installed?"
        id greeter >/dev/null 2>&1 || die "user 'greeter' does not exist"
        [ -f "$conf" ] || die "$conf not found"
        [ -f "$backup" ] || cp -p "$conf" "$backup"
        cat > "$conf" <<'TOML'
[terminal]
vt = 1

[default_session]
command = "tuigreet --time --remember --remember-session --asterisks --background matrix --matrix-colors '#d8f6ff,#2ad4f5,#8a63f0' --power-shutdown 'systemctl poweroff' --power-reboot 'systemctl reboot' --cmd start-hyprland"
user = "greeter"
TOML
        systemctl enable greetd
        # display-manager.service is only pulled in by graphical.target.
        # With multi-user.target as default, greetd would never start at boot.
        current_target=$(systemctl get-default)
        if [ "$current_target" != graphical.target ]; then
            [ -f "$target_backup" ] || echo "$current_target" > "$target_backup"
            systemctl set-default graphical.target
        fi
        echo "Done. greetd is enabled and uses tuigreet; it takes effect on the next boot."
        ;;
    undo)
        [ -f "$backup" ] || die "$backup not found; nothing to undo"
        cp -p "$backup" "$conf"
        rm -f "$backup"
        systemctl disable greetd
        if [ -f "$target_backup" ]; then
            systemctl set-default "$(cat "$target_backup")"
            rm -f "$target_backup"
        fi
        echo "Done. Restored the old greetd config and disabled greetd."
        ;;
    *)
        die "usage: sudo sh greetd-tuigreet.sh [undo]"
        ;;
esac
