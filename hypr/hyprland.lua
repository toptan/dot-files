-- Hyprland configuration, split into modules under ./modules/
-- See https://wiki.hypr.land/configuring/ for reference.
-- The order below matters: later settings override earlier ones.

require("modules.monitors")    -- monitors and workspace-to-monitor rules
require("modules.env")         -- environment variables (cursor size and theme)
require("modules.autostart")   -- programs started with Hyprland
require("modules.permissions")
require("modules.appearance")  -- gaps, borders, decoration, misc, layers
require("modules.animations")
require("modules.layouts")     -- dwindle, master, scrolling
require("modules.input")       -- keyboard, mouse, touchpad, gestures
require("modules.keybinds")
require("modules.rules")       -- window, layer and workspace rules
