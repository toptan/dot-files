-------------------
---- AUTOSTART ----
-------------------

-- See https://wiki.hypr.land/configuring/core/autostart/

-- Autostart necessary processes (like notifications daemons, status bars, etc.)
-- Or execute your favorite apps at launch like this:
--
-- hl.on("hyprland.start", function () 
--   hl.exec_cmd(terminal)
--   hl.exec_cmd("nm-applet")
--   hl.exec_cmd("waybar & hyprpaper & firefox")
-- end)

hl.on("hyprland.start", function ()
    hl.exec_cmd("hyprpaper")
    hl.exec_cmd("~/.config/hypr/scripts/hypr-notifyd.py daemon") -- before apps send notifications
    hl.exec_cmd("waybar")
    hl.exec_cmd("hyprlauncher -d")
    hl.exec_cmd("hypridle")
    hl.exec_cmd("hyprsunset")
    hl.exec_cmd("/usr/libexec/hyprpolkitagent")
    hl.exec_cmd("hyprctl setcursor Adwaita 24")
    -- eDP-1 starts on its default workspace (10); make workspace 1 the active one
    hl.exec_cmd([[hyprctl dispatch 'hl.dsp.focus({ workspace = 1 })']])
end)
