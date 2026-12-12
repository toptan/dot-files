#!/bin/sh
# Create the PAM service file that hyprlock needs to check your password.
# Usage: sudo sh hyprlock-pam.sh        create /etc/pam.d/hyprlock
#        sudo sh hyprlock-pam.sh undo   remove it again
set -eu

pam=/etc/pam.d/hyprlock

die() { echo "Error: $*" >&2; exit 1; }

[ "$(id -u)" -eq 0 ] || die "run with sudo"

case "${1:-}" in
    '')
        [ -f /etc/pam.d/common-auth ] || die "/etc/pam.d/common-auth not found"
        if [ -f "$pam" ]; then
            [ -f "$pam.before-setup" ] || cp -p "$pam" "$pam.before-setup"
        fi
        cat > "$pam" <<'PAM'
# PAM configuration file for hyprlock
auth        include     common-auth
PAM
        chmod 644 "$pam"
        echo "Done. $pam created; hyprlock can now unlock with your password."
        ;;
    undo)
        if [ -f "$pam.before-setup" ]; then
            mv "$pam.before-setup" "$pam"
            echo "Done. Restored the previous $pam."
        else
            rm -f "$pam"
            echo "Done. Removed $pam."
        fi
        ;;
    *)
        die "usage: sudo sh hyprlock-pam.sh [undo]"
        ;;
esac
