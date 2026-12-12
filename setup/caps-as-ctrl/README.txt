Caps Lock as Ctrl on the Linux text console (openSUSE Tumbleweed)
=================================================================

Why this is needed
------------------
/etc/vconsole.conf can contain XKBOPTIONS=ctrl:nocaps, but that applies to
graphical sessions. The text console loads the keymap named by KEYMAP, so it
needs a small custom keymap. Caps Lock is keycode 58.

Before you start
----------------
Switch to a text console (Ctrl+Alt+F3) and make sure Caps Lock is off,
otherwise you may be stuck with it on. Run the commands from this folder.

Files
-----
caps-ctrl.sh   makes the change permanent, or undoes it
README.txt     these instructions

1. Try it first (lasts until reboot)
------------------------------------
printf 'include "/usr/share/kbd/keymaps/xkb/us.map.gz"\nkeycode 58 = Control\n' > /tmp/us-nocaps.map
sudo loadkeys /tmp/us-nocaps.map

Test: hold Caps Lock and press C or L.
Undo: sudo loadkeys us

2. Make it permanent
--------------------
sudo sh caps-ctrl.sh

3. Undo the permanent change
----------------------------
sudo sh caps-ctrl.sh undo

Doing it by hand instead of using the script
--------------------------------------------
(after creating /tmp/us-nocaps.map as in step 1)

sudo cp /tmp/us-nocaps.map /usr/share/kbd/keymaps/us-nocaps.map
sudo sed -i 's/^KEYMAP=.*/KEYMAP=us-nocaps/' /etc/vconsole.conf
sudo systemctl restart systemd-vconsole-setup

Notes
-----
- Early boot prompt (disk password): if Caps Lock does not act as Ctrl there,
  rebuild the initrd with: sudo dracut -f
  If you did that, run it again after undoing.
- If you later change keyboard settings with localectl or YaST, check that
  /etc/vconsole.conf still says KEYMAP=us-nocaps.
- This keymap is based on the US layout.

4. Hyprland
-----------
Hyprland has its own keyboard settings; the console keymap and
/etc/vconsole.conf do not affect it. caps-ctrl.sh does not change this.

In ~/.config/hypr/modules/input.lua, inside input = { ... }, set:

    kb_options = "ctrl:nocaps",

Then reload (without sudo):

    hyprctl reload

Check:

    hyprctl configerrors
    hyprctl getoption input:kb_options     (should show ctrl:nocaps)

Undo: set kb_options = "" and reload.
