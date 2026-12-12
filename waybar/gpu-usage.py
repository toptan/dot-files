#!/usr/bin/python3
"""Intel GPU usage for waybar.

The i915 driver exposes no "busy %" file, so this measures how long the GPU was
NOT in its RC6 sleep state. That needs no root, but it is an estimate of how
busy the GPU is, not a per-engine load like intel_gpu_top shows.
"""
import glob
import json
import time

INTERVAL = 3


def read(path):
    with open(path) as f:
        return int(f.read())


gt = glob.glob("/sys/class/drm/card*/gt/gt0")[0]
residency = f"{gt}/rc6_residency_ms"
frequency = f"{gt}/../../gt_act_freq_mhz"

last_idle, last_time = read(residency), time.monotonic()
while True:
    time.sleep(INTERVAL)
    idle, now = read(residency), time.monotonic()
    busy = 1 - (idle - last_idle) / ((now - last_time) * 1000)
    usage = round(100 * min(max(busy, 0), 1))
    last_idle, last_time = idle, now
    print(json.dumps({
        "text": f" {usage}%",
        "tooltip": f"Intel GPU busy (awake) {usage}%\nClock: {read(frequency)} MHz",
    }), flush=True)
