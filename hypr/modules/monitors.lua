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
    scale    = "auto",
})

-- External monitors: main, on the left at the origin. Only one of them is ever
-- connected. Both end up 2560 logical px wide, so eDP-1's position fits either.
local externals = {
    ["DP-3"]     = "1.5", -- 4K
    ["HDMI-A-1"] = "1",   -- native 2560x1440
}

for output, scale in pairs(externals) do
    hl.monitor({
        output   = output,
        mode     = "preferred",
        position = "0x0",
        scale    = scale,
    })
end

-- Workspace 1 lives on the external monitor (falls back to eDP-1 when none is
-- connected). A rule can name only one monitor, so point it at the current one.
local function workspace_1_on(output)
    hl.workspace_rule({
        workspace  = "1",
        monitor    = output,
        default    = true,
        persistent = true,
    })
end

workspace_1_on(hl.get_monitor("HDMI-A-1") and "HDMI-A-1" or "DP-3")

-- at login and when a monitor is plugged in
hl.on("monitor.added", function(monitor)
    if externals[monitor.name] then
        workspace_1_on(monitor.name)
        hl.dispatch(hl.dsp.workspace.move({ workspace = 1, monitor = monitor.name }))
    end
end)

-- Workspace 10 (the "0" key) lives on the laptop screen when an external monitor is connected
hl.workspace_rule({
    workspace  = "10",
    monitor    = "eDP-1",
    default    = true,
    persistent = true,
})
