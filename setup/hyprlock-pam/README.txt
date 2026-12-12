hyprlock: PAM service file and lock keybind (openSUSE Tumbleweed, Hyprland)
===========================================================================

Why this is needed
------------------
hyprlock checks your password through PAM, and PAM only reads service files from
/etc/pam.d/. hyprlock built from source installs its PAM file into
~/.local/etc/pam.d/, where PAM never looks, and that file includes "login",
which does not exist on Tumbleweed. Without /etc/pam.d/hyprlock the screen can
be locked but not unlocked.

Before you start
----------------
Make sure hyprlock is installed:
  command -v hyprlock

Check that you have a second way in, in case unlocking fails: a text console
(Ctrl+Alt+F3, log in, then: pkill hyprlock).

Files
-----
hyprlock-pam.sh   creates /etc/pam.d/hyprlock, or removes it again
README.txt        these instructions

1. Create the PAM file
----------------------
sudo sh hyprlock-pam.sh

The file contains:

    # PAM configuration file for hyprlock
    auth        include     common-auth

If /etc/pam.d/hyprlock already exists the script saves it as
/etc/pam.d/hyprlock.before-setup first.

2. Try it
---------
hyprlock

Type your password and press Enter. If it does not unlock, switch to a text
console and run: pkill hyprlock

3. Undo
-------
sudo sh hyprlock-pam.sh undo

Doing it by hand instead of using the script
--------------------------------------------
printf '# PAM configuration file for hyprlock\nauth        include     common-auth\n' | sudo tee /etc/pam.d/hyprlock

Undo by hand: sudo rm /etc/pam.d/hyprlock

4. Hyprland
-----------
The lock keybind and the idle lock are separate from the PAM file.

Keybind: in ~/.config/hypr/modules/keybinds.lua add

    hl.bind(mainMod .. " + L", hl.dsp.exec_cmd("test -e /etc/pam.d/hyprlock && (pidof hyprlock || hyprlock)"))

Super+L then locks the screen. The "test -e" part makes the key do nothing until
/etc/pam.d/hyprlock exists, so you cannot lock yourself out by accident.
"pidof hyprlock ||" avoids starting a second lock screen.

Idle lock: hypridle runs "loginctl lock-session" after 5 minutes (see
~/.config/hypr/hypridle.conf), which in turn runs "pidof hyprlock || hyprlock".
It needs the same PAM file.

Reload without logging out:

    hyprctl reload
    hyprctl configerrors

Notes
-----
- hyprlock installed to ~/.local/bin is found by keybinds only if Hyprland's PATH
  contains ~/.local/bin. Check: tr '\0' '\n' < /proc/$(pgrep -x Hyprland)/environ | grep ^PATH=
- The lock screen look is set in ~/.config/hypr/hyprlock.conf.
- If you later install hyprlock from the openSUSE package, it ships its own
  /etc/pam.d/hyprlock; run "sudo sh hyprlock-pam.sh undo" first so the package
  can put its file in place.
