------------------
---- MONITORS ----
------------------

-- See https://wiki.hypr.land/configuring/core/monitors/
hl.monitor({
    output   = "",
    mode     = "preferred",
    position = "auto",
    scale    = "auto",
})

hl.monitor({
    output   = "eDP-1",
    mode     = "preferred",
    position = "2560x0", -- right of the external monitor (3840 / 1.5 = 2560 logical px)
    scale    = "1.25",
})

-- External monitor: main, on the left at the origin
hl.monitor({
    output   = "DP-3",
    mode     = "preferred",
    position = "0x0",
    scale    = "1.5",
})

-- Workspace 1 lives on the external monitor (falls back to eDP-1 when it is not connected)
hl.workspace_rule({
    workspace  = "1",
    monitor    = "DP-3",
    default    = true,
    persistent = true,
})

-- Workspace 10 (the "0" key) lives on the laptop screen when an external monitor is connected
hl.workspace_rule({
    workspace  = "10",
    monitor    = "eDP-1",
    default    = true,
    persistent = true,
})
