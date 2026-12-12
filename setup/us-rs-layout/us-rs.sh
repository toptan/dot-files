#!/bin/sh
# US + Serbian Latin on the Linux text console, toggled with Alt+Shift.
# Caps Lock keeps acting as Ctrl.
# Usage: sudo sh us-rs.sh        apply
#        sudo sh us-rs.sh undo   go back to the previous KEYMAP
set -eu

conf=/etc/vconsole.conf
backup=$conf.before-us-rs
map=/usr/share/kbd/keymaps/us-rs.map

die() { echo "Error: $*" >&2; exit 1; }

get_keymap() { sed -n 's/^KEYMAP=//p' "$1" | tr -d '"'; }

set_keymap() {
    if grep -q '^KEYMAP=' "$conf"; then
        sed -i "s/^KEYMAP=.*/KEYMAP=$1/" "$conf"
    else
        echo "KEYMAP=$1" >> "$conf"
    fi
    systemctl restart systemd-vconsole-setup
}

[ "$(id -u)" -eq 0 ] || die "run with sudo"
[ -f "$conf" ] || die "$conf not found"

current=$(get_keymap "$conf")

case "${1:-}" in
    '')
        case "$current" in
            ''|us|us-nocaps|us-rs) ;;
            *) die "KEYMAP is '$current'; this script only handles the US layout" ;;
        esac
        command -v ckbcomp >/dev/null || zypper install console-setup
        command -v ckbcomp >/dev/null || die "ckbcomp not found"
        tmp=$(mktemp)
        trap 'rm -f "$tmp"' EXIT
        ckbcomp -layout us,rs -variant ,latin \
            -option grp:alt_shift_toggle,ctrl:nocaps > "$tmp"
        [ -s "$tmp" ] || die "ckbcomp produced an empty keymap"
        # Compile once to catch errors before touching the system.
        loadkeys --mktable "$tmp" > /dev/null || die "keymap does not compile"
        [ "$current" = us-rs ] || cp -p "$conf" "$backup"
        install -m 644 "$tmp" "$map"
        set_keymap us-rs
        echo "Done. Alt+Shift toggles US / Serbian Latin on the text console."
        ;;
    undo)
        [ "$current" = us-rs ] || die "KEYMAP is '$current', not us-rs; nothing to undo"
        previous=us-nocaps
        [ ! -f "$backup" ] || previous=$(get_keymap "$backup")
        previous=${previous:-us}
        if [ "$previous" = us-nocaps ] && [ ! -f /usr/share/kbd/keymaps/us-nocaps.map ]; then
            previous=us
        fi
        set_keymap "$previous"
        rm -f "$map" "$backup"
        echo "Done. Restored KEYMAP=$previous."
        ;;
    *)
        die "usage: sudo sh us-rs.sh [undo]"
        ;;
esac
