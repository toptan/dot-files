#!/bin/sh
# Build the mimeinfo.cache for Flatpak-exported apps, so the desktop portal can
# find which app opens a link type (slack://, zoommtg://, ...).
# Usage: sudo sh flatpak-mime-cache.sh        build / refresh the caches
#        sudo sh flatpak-mime-cache.sh undo   remove the caches again
set -eu

system_dir=/var/lib/flatpak/exports/share/applications
user_dir=${SUDO_USER:+$(getent passwd "$SUDO_USER" | cut -d: -f6)/.local/share/flatpak/exports/share/applications}

die() { echo "Error: $*" >&2; exit 1; }

[ "$(id -u)" -eq 0 ] || die "run with sudo"

case "${1:-}" in
    '')
        command -v update-desktop-database >/dev/null || zypper install desktop-file-utils
        command -v update-desktop-database >/dev/null || die "update-desktop-database not found"
        for d in "$system_dir" "$user_dir"; do
            [ -n "$d" ] && [ -d "$d" ] || continue
            update-desktop-database "$d"
            echo "Updated $d/mimeinfo.cache"
        done
        echo "Done."
        ;;
    undo)
        for d in "$system_dir" "$user_dir"; do
            [ -n "$d" ] && [ -d "$d" ] || continue
            rm -f "$d/mimeinfo.cache"
        done
        echo "Done. Caches removed. The desktop-file-utils package stays."
        ;;
    *)
        die "usage: sudo sh flatpak-mime-cache.sh [undo]"
        ;;
esac
