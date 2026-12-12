#!/bin/sh
# Screenshot the monitor the mouse cursor is on. Usage: screenshot-cursor-monitor.sh DIR
pos=$(hyprctl -j cursorpos)
# Monitor size is in pixels; divide by the scale (and swap if rotated) to compare.
name=$(hyprctl -j monitors | jq -r --argjson c "$pos" '
    first(.[]
      | (if .transform % 2 == 1 then [.height, .width] else [.width, .height] end) as [$w, $h]
      | select($c.x >= .x and $c.x < .x + $w / .scale and $c.y >= .y and $c.y < .y + $h / .scale)
    ).name')
exec hyprshot -m output -m "${name:?no monitor under the cursor}" -o "$1"
