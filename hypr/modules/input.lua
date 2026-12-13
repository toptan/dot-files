---------------
---- INPUT ----
---------------

hl.config({
    input = {
        kb_layout  = "us,rs,rs",
        kb_variant = ",,latin", -- US, Serbian (Cyrillic), Serbian Latin
        kb_model   = "",
        kb_options = "grp:alt_shift_toggle,ctrl:nocaps",
        kb_rules   = "",

        follow_mouse = 1,

        sensitivity = 0, -- -1.0 - 1.0, 0 means no modification.

        natural_scroll = true, -- mouse

        touchpad = {
            natural_scroll = true,
            scroll_factor  = 0.67, -- one third slower than the default 1.0
            tap_to_click   = false, -- only a physical press clicks, not a touch
        },
    },
})

hl.gesture({
    fingers = 3,
    direction = "horizontal",
    action = "workspace"
})

-- Example per-device config
-- See https://wiki.hypr.land/configuring/core/devices/ for more
hl.device({
    name        = "epic-mouse-v1",
    sensitivity = -0.5,
})
