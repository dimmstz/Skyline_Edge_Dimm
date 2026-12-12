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

main = (root / "app/src/main/java/org/stratoemu/strato/MainActivity.kt").read_text(encoding="utf-8")
assert "binding.searchIcon" not in main, "MainActivity must not reference the removed header search button."
assert "toggleSearch()" not in main, "Search visibility must not be toggled off."
assert "binding.searchBar.isVisible = true" in main, "MainActivity must keep the search bar visible."
assert "adapter.filter.filter(text.toString())" in main, "Search filtering must remain connected."
assert "window.statusBarColor = Color.rgb(8, 24, 50)" in main, "Status bar must use the dark library header color."
assert "isAppearanceLightStatusBars = false" in main, "Status bar icons must remain light on the dark surface."
print("PASS: persistent search, removed header search button, live filtering, and readable dark status bar.")
