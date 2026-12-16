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
    position = "auto-right", -- right of the external monitor, whatever its width
    scale    = "auto",
})

-- External monitors: main, on the left at the origin. Only one of them is ever
-- connected.
local externals = {
    ["DP-3"]     = "1.5", -- 4K
    ["HDMI-A-1"] = "1",   -- native 2560x1440
    ["DP-1"]     = "1",   -- ultrawide 3440x1440
}

-- the others run at their preferred mode
local modes = {
    ["DP-1"] = "3440x1440@74.98", -- preferred is 60 Hz
}

for output, scale in pairs(externals) do
    hl.monitor({
        output   = output,
        mode     = modes[output] or "preferred",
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

local connected = "DP-3"
for output in pairs(externals) do
    if hl.get_monitor(output) then
        connected = output
    end
end
workspace_1_on(connected)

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
