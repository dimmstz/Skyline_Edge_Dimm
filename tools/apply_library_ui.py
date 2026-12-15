#!/usr/bin/env python3
"""Patch the pinned Strato Mali library UI for single-tap launch and long-press actions."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

if len(sys.argv) != 2:
    raise SystemExit("usage: apply_library_ui.py <strato-source-root>")
root = Path(sys.argv[1]).resolve()

def replace_once(path, old, new):
    p = root / path
    if not p.is_file():
        raise SystemExit(f"Required file missing: {path}")
    s = p.read_text(encoding="utf-8")
    n = s.count(old)
    if n != 1:
        raise SystemExit(f"{path}: expected one patch anchor, found {n}: {old[:90]!r}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8")

main = "app/src/main/java/org/stratoemu/strato/MainActivity.kt"


replace_once(main,
    "    private fun selectGame(appItem : AppItem) {\n        if (binding.swipeRefreshLayout.isRefreshing) return\n        if (selectedGameKey == appItem.key()) {\n            if (appSettings.selectAction) selectShowGameDialog(appItem) else launchGame(appItem)\n        } else {\n            updateSelectedGame(appItem)\n        }\n    }\n",
    "    private fun selectGame(appItem : AppItem) {\n        if (binding.swipeRefreshLayout.isRefreshing) return\n        launchGame(appItem)\n    }\n\n    private fun showGameOptions(appItem : AppItem) {\n        if (binding.swipeRefreshLayout.isRefreshing) return\n        updateSelectedGame(appItem)\n        selectShowGameDialog(appItem)\n    }\n")
replace_once(main,
    "    private fun AppItem.toViewItem() = AppViewItem(layoutType, this, ::selectGame, ::selectShowGameDialog) { selectedGameKey == it.key() }\n",
    "    private fun AppItem.toViewItem() = AppViewItem(layoutType, this, ::selectGame, ::showGameOptions) { selectedGameKey == it.key() }\n")
replace_once(main,
    "        binding.playButton.setOnClickListener { selectedGame?.let(::launchGame) }\n        binding.detailsButton.setOnClickListener { selectedGame?.let(::selectShowGameDialog) }\n\n",
    "")
replace_once(main,
    "        binding.featuredPanel.isVisible = appItem != null\n        binding.featuredTitle.text = appItem?.title.orEmpty()\n        val playable = appItem?.loaderResult == LoaderResult.Success\n        binding.featuredStatus.text = if (playable) getString(R.string.mali_ready)\n            else appItem?.loaderResultString(this).orEmpty()\n        binding.playButton.isEnabled = playable\n        binding.detailsButton.isEnabled = appItem != null\n",
    "")
replace_once(main,
    "        binding.navInstall.isEnabled = appItem != null\n",
    "        binding.navInstall.isEnabled = appItem != null\n")
# Keep the library search field visible at all times; search is no longer a header action.
replace_once(main,
    "            binding.searchIcon.setOnClickListener { toggleSearch() }\n",
    "")
replace_once(main,
    "        binding.searchBar.apply {\n",
    "        binding.searchBar.isVisible = true\n        binding.searchBar.apply {\n")
replace_once(main,
    "            if (binding.searchBar.isVisible) toggleSearch()\n            binding.searchBar.text = \"\"\n",
    "            binding.searchBar.text = \"\"\n            binding.searchBar.clearFocus()\n")
replace_once(main,
    "    private fun toggleSearch() {\n        val show = !binding.searchBar.isVisible\n        binding.searchBar.isVisible = show\n        onBackPressedCallback.isEnabled = show\n        if (show) {\n            binding.appBarLayout.setExpanded(true)\n            binding.searchBar.focusSearch()\n        } else {\n            binding.searchBar.text = \"\"\n            binding.searchBar.clearFocus()\n            val keyboard = getSystemService(INPUT_METHOD_SERVICE) as InputMethodManager\n            keyboard.hideSoftInputFromWindow(binding.searchBar.windowToken, 0)\n        }\n    }\n",
    "")
replace_once(main,
    "            if (binding.searchBar.isVisible) {\n                toggleSearch()\n            } else {\n                isEnabled = false\n                onBackPressedDispatcher.onBackPressed()\n            }",
    "            if (binding.searchBar.text.isNotEmpty()) {\n                binding.searchBar.text = \"\"\n                binding.searchBar.clearFocus()\n            } else {\n                isEnabled = false\n                onBackPressedDispatcher.onBackPressed()\n            }")
replace_once(main,
    "            if (!onBackPressedCallback.isEnabled && !text.isNullOrEmpty()) {\n                onBackPressedCallback.isEnabled = true\n            }",
    "            onBackPressedCallback.isEnabled = !text.isNullOrEmpty()")
replace_once(main,
    "        onBackPressedCallback.isEnabled = binding.searchBar.hasFocus() || binding.searchBar.text.isNotEmpty()",
    "        onBackPressedCallback.isEnabled = binding.searchBar.text.isNotEmpty()")
replace_once(main,
    "        WindowCompat.getInsetsController(window, window.decorView).isAppearanceLightStatusBars = false",
    "        window.statusBarColor = Color.rgb(8, 24, 50)\n        if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.Q) {\n            window.isStatusBarContrastEnforced = false\n        }\n        WindowCompat.getInsetsController(window, window.decorView).isAppearanceLightStatusBars = false")
# Remove the featured action panel from the library layout. The long-press dialog retains details and install actions.
layout = root / "app/src/main/res/layout/main_activity.xml"
ET.register_namespace('android', 'http://schemas.android.com/apk/res/android')
ET.register_namespace('app', 'http://schemas.android.com/apk/res-auto')
ET.register_namespace('tools', 'http://schemas.android.com/tools')
tree = ET.parse(layout)
root_node = tree.getroot()

# Replace the visible Strato Mali title and logo in the actual native games screen.
# Keep the two existing text colors untouched (mali_text and mali_cyan).
ns = "{http://schemas.android.com/apk/res/android}"
brand_logo = next((e for e in root_node.iter()
                   if e.tag == "ImageView" and e.get(ns + "src") == "@drawable/strato_mali_logo_transparent"), None)
if brand_logo is None:
    raise SystemExit("main_activity.xml: original Strato Mali logo anchor not found")
brand_logo.set(ns + "src", "@drawable/skyline_dimm_foreground")
brand_logo.set(ns + "layout_width", "42dp")
brand_logo.set(ns + "layout_height", "42dp")
brand_logo.set(ns + "scaleType", "fitCenter")
brand_logo.set(ns + "adjustViewBounds", "true")
brand_logo.set(ns + "padding", "2dp")
brand_logo.set(ns + "contentDescription", "@string/app_name")

brand_title = next((e for e in root_node.iter()
                    if e.tag == "TextView" and e.get(ns + "text") == "Strato"), None)
brand_suffix = next((e for e in root_node.iter()
                     if e.tag == "TextView" and e.get(ns + "text") == " Mali"), None)
if brand_title is None or brand_suffix is None:
    raise SystemExit("main_activity.xml: split Strato Mali title anchors not found")
brand_title.set(ns + "text", "Skyline")
brand_suffix.set(ns + "text", " Dimm")

featured = root_node.find(".//*[@android:id='@+id/featured_panel']", {"android": "http://schemas.android.com/apk/res/android"})
if featured is None:
    raise SystemExit("main_activity.xml: featured_panel anchor not found")
parent = next((p for p in root_node.iter() if featured in list(p)), None)
if parent is None:
    raise SystemExit("main_activity.xml: featured_panel parent not found")
parent.remove(featured)
# Preserve the log action in the header after removing its old featured-panel container.
ns = "{http://schemas.android.com/apk/res/android}"
log_button = ET.Element("ImageButton", {
    ns+"id": "@+id/log_icon",
    ns+"layout_width": "40dp",
    ns+"layout_height": "40dp",
    ns+"layout_marginEnd": "8dp",
    ns+"background": "@drawable/mali_circle_button",
    ns+"contentDescription": "@string/share_logs",
    ns+"padding": "10dp",
    ns+"src": "@drawable/ic_log",
    ns+"tint": "@color/mali_text"
})
search = next((e for e in root_node.iter() if e.tag == "ImageButton" and e.attrib.get(ns+"id") == "@+id/search_icon"), None)
if search is None:
    raise SystemExit("main_activity.xml: header search_icon anchor not found")
search_parent = next((p for p in root_node.iter() if search in list(p)), None)
if search_parent is None:
    raise SystemExit("main_activity.xml: header search_icon parent not found")
search_parent.remove(search)
settings = next((e for e in root_node.iter() if e.tag == "ImageButton" and e.attrib.get(ns+"id") == "@+id/settings_icon"), None)
if settings is None:
    raise SystemExit("main_activity.xml: settings_icon anchor not found")
settings_parent = next((p for p in root_node.iter() if settings in list(p)), None)
if settings_parent is None:
    raise SystemExit("main_activity.xml: settings_icon parent not found")
settings_parent.insert(list(settings_parent).index(settings), log_button)

# The search field is always part of the expanded app bar and remains available while scrolling.
search_bar = next((e for e in root_node.iter() if e.tag.endswith("SearchBarView") and e.attrib.get(ns+"id") == "@+id/search_bar"), None)
if search_bar is None:
    raise SystemExit("main_activity.xml: search_bar anchor not found")
search_bar.set(ns+"visibility", "visible")
search_bar.set(ns+"layout_marginTop", "4dp")
search_bar.set(ns+"layout_marginBottom", "12dp")
ET.indent(tree, space="    ")
tree.write(layout, encoding="utf-8", xml_declaration=True)
# Fail closed if the rewrite removed or renamed any views still referenced by MainActivity.
check_tree = ET.parse(layout)
check_root = check_tree.getroot()
required_ids = {
    'app_bar_layout', 'app_list', 'library_dock', 'nav_games', 'nav_install',
    'nav_add', 'swipe_refresh_layout', 'search_bar',
    'settings_icon', 'rom_placeholder', 'log_icon'
}
actual_ids = {value.rsplit('/', 1)[-1] for element in check_root.iter()
              for key, value in element.attrib.items() if key == ns + 'id'}
missing_ids = sorted(required_ids - actual_ids)
if missing_ids:
    raise SystemExit('main_activity.xml lost required view IDs: ' + ', '.join(missing_ids))
print("Applied Skyline Dimm library UI: centered launcher branding, single-tap launch, long-press actions, persistent search field, removed header search icon, and dark status bar.")
