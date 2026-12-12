#!/bin/sh
# Permanently make Caps Lock act as Ctrl on the Linux text console.
# Usage: sudo sh caps-ctrl.sh        apply
#        sudo sh caps-ctrl.sh undo   go back to KEYMAP=us
set -eu

conf=/etc/vconsole.conf
base=/usr/share/kbd/keymaps/xkb/us.map.gz
map=/usr/share/kbd/keymaps/us-nocaps.map

die() { echo "Error: $*" >&2; exit 1; }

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

current=$(sed -n 's/^KEYMAP=//p' "$conf" | tr -d '"')
case "$current" in
    ''|us|us-nocaps) ;;
    *) die "KEYMAP is '$current'; this script only handles the US layout" ;;
esac

case "${1:-}" in
    '')
        [ -f "$base" ] || die "$base not found"
        tmp=$(mktemp)
        trap 'rm -f "$tmp"' EXIT
        printf 'include "%s"\nkeycode 58 = Control\n' "$base" > "$tmp"
        # Compile once to catch errors before touching the system.
        loadkeys --mktable "$tmp" > /dev/null || die "keymap does not compile"
        [ -f "$conf.before-nocaps" ] || cp -p "$conf" "$conf.before-nocaps"
        install -m 644 "$tmp" "$map"
        set_keymap us-nocaps
        echo "Done. Caps Lock now acts as Ctrl on the text console."
        ;;
    undo)
        set_keymap us
        rm -f "$map"
        echo "Done. Restored KEYMAP=us."
        ;;
    *)
        die "usage: sudo sh caps-ctrl.sh [undo]"
        ;;
esac
