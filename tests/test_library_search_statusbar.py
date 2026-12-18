#!/usr/bin/env python3
"""Regression checks for the persistent library search and dark system status bar."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

if len(sys.argv) != 2:
    raise SystemExit("usage: test_library_search_statusbar.py <strato-source-root>")
root = Path(sys.argv[1])
layout = ET.parse(root / "app/src/main/res/layout/main_activity.xml").getroot()
android = "{http://schemas.android.com/apk/res/android}"
views = list(layout.iter())
header_search_icons = [
    view for view in views
    if view.tag == "ImageButton" and view.get(android + "id") == "@+id/search_icon"
]
assert not header_search_icons, "The separate search action icon must be removed from the library header."
search_bar = next(
    (view for view in views if view.tag.endswith("SearchBarView") and view.get(android + "id") == "@+id/search_bar"),
    None,
)
assert search_bar is not None, "The persistent search bar must remain in the layout."
assert search_bar.get(android + "visibility") == "visible", "The search bar must be visible by default."

# The games-screen branding must no longer expose the old Strato Mali name/logo.
logo = next((view for view in views if view.tag == "ImageView"
             and view.get(android + "contentDescription") == "@string/app_name"), None)
assert logo is not None, "Skyline Dimm logo must be present in the games-screen header."
assert logo.get(android + "src") == "@drawable/skyline_dimm_header"
assert logo.get(android + "layout_width") == "42dp" and logo.get(android + "layout_height") == "42dp"
assert logo.get(android + "scaleType") == "fitCenter"
assert logo.get(android + "adjustViewBounds") == "true"
brand_text = [view.get(android + "text") for view in views if view.tag == "TextView"]
assert "Skyline" in brand_text and " Dimm" in brand_text
assert "Strato" not in brand_text and " Mali" not in brand_text
# Preserve the original white/cyan title color split.
skyline = next(view for view in views if view.tag == "TextView" and view.get(android + "text") == "Skyline")
dimm = next(view for view in views if view.tag == "TextView" and view.get(android + "text") == " Dimm")
assert skyline.get(android + "textColor") == "@color/mali_text"
assert dimm.get(android + "textColor") == "@color/mali_cyan"

launcher = ET.parse(root / "app/src/main/res/drawable/skyline_dimm_foreground.xml").getroot()
group = next((node for node in launcher.iter() if node.tag == "group"), None)
assert (
    group is not None
    and group.get(android + "scaleX") == "0.72"
    and group.get(android + "scaleY") == "0.72"
), "Adaptive icon artwork must be scaled into the centered Android safe zone."
header_icon = ET.parse(root / "app/src/main/res/drawable/skyline_dimm_header.xml").getroot()
header_group = next((node for node in header_icon.iter() if node.tag == "group"), None)
assert (header_group is not None and header_group.get(android + "scaleX") is None), "In-app header logo must use the full-size centered artwork."
strings = ET.parse(root / "app/src/main/res/values/strings.xml").getroot()
app_name = strings.find("string[@name='app_name']")
assert app_name is not None and app_name.text == "Skyline Dimm"
all_string_text = " ".join((node.text or "") for node in strings.findall("string"))
assert "Strato Mali" not in all_string_text, "Legacy product name must not remain in user-facing app strings."

main_layout = (root / "app/src/main/res/layout/main_activity.xml").read_text(encoding="utf-8")
assert "@drawable/strato_mali_logo_transparent" not in main_layout
assert 'android:text="Strato"' not in main_layout and 'android:text=" Mali"' not in main_layout

main = (root / "app/src/main/java/org/stratoemu/strato/MainActivity.kt").read_text(encoding="utf-8")
assert "binding.searchIcon" not in main, "MainActivity must not reference the removed header search button."
assert "toggleSearch()" not in main, "Search visibility must not be toggled off."
assert "binding.searchBar.isVisible = true" in main, "MainActivity must keep the search bar visible."
assert "adapter.filter.filter(text.toString())" in main, "Search filtering must remain connected."
assert "window.statusBarColor = Color.rgb(8, 24, 50)" in main, "Status bar must use the dark library header color."
assert "isAppearanceLightStatusBars = false" in main, "Status bar icons must remain light on the dark surface."
print("PASS: persistent search, removed header search button, live filtering, and readable dark status bar.")
