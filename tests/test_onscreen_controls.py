#!/usr/bin/env python3
"""Static contract tests for Dimm's in-game on-screen controller options."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

if len(sys.argv) != 2:
    raise SystemExit("usage: test_onscreen_controls.py <strato-source-root>")

root = Path(sys.argv[1]).resolve()


def read(relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Missing patched source: {relative}")
    return path.read_text(encoding="utf-8")


app_settings = read("app/src/main/java/org/stratoemu/strato/settings/AppSettings.kt")
controller_view = read("app/src/main/java/org/stratoemu/strato/input/onscreen/OnScreenControllerView.kt")
controller_activity = read("app/src/main/java/org/stratoemu/strato/input/ControllerActivity.kt")
emulation_activity = read("app/src/main/java/org/stratoemu/strato/EmulationActivity.kt")
strings = read("app/src/main/res/values/dimm_onscreen_controls.xml")
menu = ET.parse(root / "app/src/main/res/menu/emulation_menu.xml").getroot()

for key in ("onScreenControlTransparency", "onScreenControlHidden", "onScreenControlAutoHideSeconds"):
    assert key in app_settings, f"Missing persistent preference: {key}"

for token in ("configureDisplay", "autoHideHandler", "refreshControlVisibility(event)", "MotionEvent.ACTION_UP", "setDuration(250L)"):
    assert token in controller_view, f"Missing runtime visibility behavior: {token}"

for token in ("showGlobalTransparencyDialog", "osc_hide_on_start", "osc_global_opacity", "osc_auto_hide"):
    assert token in controller_activity, f"Missing controller settings UI: {token}"

assert "onScreenControlTransparency" in emulation_activity
assert "onScreenControlAutoHideSeconds" in emulation_activity
assert "onScreenControlHidden || isControllerConnected()" in emulation_activity
assert "menu_controller_settings" in emulation_activity
assert emulation_activity.count("override fun onResume()") == 1, "EmulationActivity must keep a single onResume callback"

menu_ids = {item.attrib.get("{http://schemas.android.com/apk/res/android}id") for item in menu.iter("item")}
assert "@+id/menu_controller_settings" in menu_ids, "Drawer shortcut to controller settings is missing"

for key in (
    "menu_controller_settings", "osc_hide_on_start", "osc_hide_on_start_desc",
    "osc_global_opacity", "osc_transparency_percent", "osc_auto_hide",
    "osc_auto_hide_off", "osc_auto_hide_seconds",
):
    assert f'name="{key}"' in strings, f"Missing localized resource: {key}"

print("On-screen controller settings verified: persistent opacity, start-hidden, inactivity auto-hide, touch-to-reveal and in-game drawer navigation.")
