US + Serbian Latin keyboard, Alt+Shift to toggle (openSUSE Tumbleweed)
=====================================================================

Why this is needed
------------------
The text console has no layout switcher. It loads one keymap, so both layouts
and the toggle must be in that one file. ckbcomp (package console-setup)
builds it from the same XKB layouts that graphical sessions use. The keymap
also keeps Caps Lock as Ctrl.

Before you start
----------------
Switch to a text console (Ctrl+Alt+F3) and make sure Caps Lock is off.
Run the commands from this folder.

Files
-----
us-rs.sh     makes the change permanent, or undoes it
README.txt   these instructions

1. Try it first (lasts until reboot)
------------------------------------
sudo zypper install console-setup
ckbcomp -layout us,rs -variant ,latin -option grp:alt_shift_toggle,ctrl:nocaps > ~/us-rs.map
sudo loadkeys -u ~/us-rs.map

Test: press Alt+Shift, then the keys [ ] ; ' \  (should give Serbian letters).
Press Alt+Shift again to return to US. Check that Caps Lock + C is Ctrl+C.
Undo: sudo loadkeys us-nocaps     (or: sudo loadkeys us)

2. Make it permanent
--------------------
sudo sh us-rs.sh

The script installs console-setup if missing, writes
/usr/share/kbd/keymaps/us-rs.map, saves /etc/vconsole.conf as
/etc/vconsole.conf.before-us-rs and sets KEYMAP=us-rs.

3. Undo the permanent change
----------------------------
sudo sh us-rs.sh undo

This restores the previous KEYMAP and removes the new files. The
console-setup package stays; remove it with:
sudo zypper remove console-setup

Doing it by hand instead of using the script
--------------------------------------------
(after creating ~/us-rs.map as in step 1)

sudo cp ~/us-rs.map /usr/share/kbd/keymaps/us-rs.map
sudo sed -i 's/^KEYMAP=.*/KEYMAP=us-rs/' /etc/vconsole.conf
sudo systemctl restart systemd-vconsole-setup

Undo by hand: put the old KEYMAP back (us-nocaps) in the same way.

Notes
-----
- Serbian Latin is QWERTZ: Y and Z swap places. To keep them as on the US
  keyboard, use -variant ,latinyz (also change it in us-rs.sh).
- Boot is in US layout; toggle to get Serbian.
- Early boot prompt (disk password): to get the keymap there too, run
  sudo dracut -f   (run it again after undoing).
- caps-as-ctrl/caps-ctrl.sh refuses to run while KEYMAP=us-rs. Undo this
  change first.
- If you later use localectl or YaST for keyboard settings, check that
  /etc/vconsole.conf still says KEYMAP=us-rs.
- The font eurlatgr should cover the Serbian Latin letters.

4. Hyprland
-----------
Hyprland has its own keyboard settings; us-rs.sh does not change them.

In ~/.config/hypr/modules/input.lua, inside input = { ... }, set:

    kb_layout  = "us,rs",
    kb_variant = ",latin",
    kb_options = "grp:alt_shift_toggle,ctrl:nocaps",

Then reload (without sudo):

    hyprctl reload
    hyprctl configerrors

Undo: set kb_layout = "us", kb_variant = "", kb_options = "ctrl:nocaps"
and reload.
