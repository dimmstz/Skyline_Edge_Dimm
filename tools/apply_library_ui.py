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
    "import android.content.Intent\n",
    "import android.content.Intent\nimport android.content.pm.ActivityInfo\n")
replace_once(main,
    "            binding.searchIcon.setOnClickListener { toggleSearch() }\n",
    "            binding.floatingSearchIcon.setOnClickListener { toggleSearch() }\n")
replace_once(main,
    "        binding.playButton.setOnClickListener { selectedGame?.let(::launchGame) }\n        binding.detailsButton.setOnClickListener { selectedGame?.let(::selectShowGameDialog) }\n",
    "        binding.orientationButton.setOnClickListener { toggleLibraryOrientation() }\n")
replace_once(main,
    "    private fun selectGame(appItem : AppItem) {\n        if (binding.swipeRefreshLayout.isRefreshing) return\n        if (selectedGameKey == appItem.key()) {\n            if (appSettings.selectAction) selectShowGameDialog(appItem) else launchGame(appItem)\n        } else {\n            updateSelectedGame(appItem)\n        }\n    }\n",
    "    private fun selectGame(appItem : AppItem) {\n        if (binding.swipeRefreshLayout.isRefreshing) return\n        launchGame(appItem)\n    }\n\n    private fun showGameOptions(appItem : AppItem) {\n        if (binding.swipeRefreshLayout.isRefreshing) return\n        updateSelectedGame(appItem)\n        selectShowGameDialog(appItem)\n    }\n\n    private fun toggleLibraryOrientation() {\n        requestedOrientation = if (resources.configuration.orientation == android.content.res.Configuration.ORIENTATION_LANDSCAPE)\n            ActivityInfo.SCREEN_ORIENTATION_PORTRAIT else ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE\n    }\n")
replace_once(main,
    "    private fun AppItem.toViewItem() = AppViewItem(layoutType, this, ::selectGame, ::selectShowGameDialog) { selectedGameKey == it.key() }\n",
    "    private fun AppItem.toViewItem() = AppViewItem(layoutType, this, ::selectGame, ::showGameOptions) { selectedGameKey == it.key() }\n")
replace_once(main,
    "        binding.featuredPanel.isVisible = appItem != null\n        binding.featuredTitle.text = appItem?.title.orEmpty()\n        val playable = appItem?.loaderResult == LoaderResult.Success\n        binding.featuredStatus.text = if (playable) getString(R.string.mali_ready)\n            else appItem?.loaderResultString(this).orEmpty()\n        binding.playButton.isEnabled = playable\n        binding.detailsButton.isEnabled = appItem != null\n",
    "")
replace_once(main,
    "        binding.navInstall.isEnabled = appItem != null\n",
    "        binding.navInstall.isEnabled = appItem != null\n")
# Remove the featured action panel from the library layout. The long-press dialog retains details and install actions.
layout = root / "app/src/main/res/layout/main_activity.xml"
ET.register_namespace('android', 'http://schemas.android.com/apk/res/android')
ET.register_namespace('app', 'http://schemas.android.com/apk/res-auto')
ET.register_namespace('tools', 'http://schemas.android.com/tools')
tree = ET.parse(layout)
root_node = tree.getroot()
featured = root_node.find(".//*[@android:id='@+id/featured_panel']", {"android": "http://schemas.android.com/apk/res/android"})
if featured is None:
    raise SystemExit("main_activity.xml: featured_panel anchor not found")
parent = next((p for p in root_node.iter() if featured in list(p)), None)
if parent is None:
    raise SystemExit("main_activity.xml: featured_panel parent not found")
parent.remove(featured)
# Add a compact orientation toggle immediately after the Strato Mali title and before search.
ns = "{http://schemas.android.com/apk/res/android}"
appbar = root_node.find(".//{http://schemas.android.com/apk/res-auto}x") if False else None
title = next((e for e in root_node.iter() if e.tag == "TextView" and e.attrib.get(ns+"text") == " Mali"), None)
if title is None:
    raise SystemExit("main_activity.xml: Strato Mali title anchor not found")
parent = next(p for p in root_node.iter() if title in list(p))
button = ET.Element("ImageButton", {
    ns+"id": "@+id/orientation_button",
    ns+"layout_width": "40dp",
    ns+"layout_height": "40dp",
    ns+"layout_marginEnd": "8dp",
    ns+"background": "@drawable/mali_circle_button",
    ns+"contentDescription": "Alternar orientação da biblioteca",
    ns+"padding": "10dp",
    ns+"src": "@android:drawable/ic_menu_rotate",
    ns+"tint": "@color/mali_text"
})
parent.insert(list(parent).index(title)+1, button)
# Preserve the log action in the header after removing its old featured-panel container.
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
    raise SystemExit("main_activity.xml: search_icon anchor not found")
parent.insert(list(parent).index(title) + 2, log_button)

# Keep the original header search view in place but hidden. A separate floating
# control avoids reparenting a view that ViewBinding resolves from the original tree.
search = next((e for e in root_node.iter() if e.tag == "ImageButton" and e.attrib.get(ns+"id") == "@+id/search_icon"), None)
if search is None:
    raise SystemExit("main_activity.xml: search_icon anchor not found")
search.set(ns+"visibility", "gone")
floating_search = ET.Element("ImageButton", {
    ns+"id": "@+id/floating_search_icon",
    ns+"layout_width": "52dp",
    ns+"layout_height": "52dp",
    ns+"layout_gravity": "bottom|end",
    ns+"layout_marginEnd": "22dp",
    ns+"layout_marginBottom": "104dp",
    ns+"elevation": "8dp",
    ns+"padding": "13dp",
    ns+"background": "@drawable/mali_circle_button",
    ns+"contentDescription": "@string/search",
    ns+"src": "@drawable/ic_search",
    ns+"tint": "@color/mali_text"
})
root_node.append(floating_search)

ET.indent(tree, space="    ")
tree.write(layout, encoding="utf-8", xml_declaration=True)
# Fail closed if the rewrite removed or renamed any views still referenced by MainActivity.
check_tree = ET.parse(layout)
check_root = check_tree.getroot()
required_ids = {
    'app_bar_layout', 'app_list', 'library_dock', 'nav_games', 'nav_install',
    'nav_add', 'swipe_refresh_layout', 'search_bar', 'search_icon', 'floating_search_icon',
    'settings_icon', 'rom_placeholder', 'orientation_button', 'log_icon'
}
actual_ids = {value.rsplit('/', 1)[-1] for element in check_root.iter()
              for key, value in element.attrib.items() if key == ns + 'id'}
missing_ids = sorted(required_ids - actual_ids)
if missing_ids:
    raise SystemExit('main_activity.xml lost required view IDs: ' + ', '.join(missing_ids))
search_views = [e for e in check_root.iter() if e.attrib.get(ns + 'id') == '@+id/search_icon']
floating_views = [e for e in check_root.iter() if e.attrib.get(ns + 'id') == '@+id/floating_search_icon']
if len(search_views) != 1 or search_views[0].attrib.get(ns + 'visibility') != 'gone':
    raise SystemExit('main_activity.xml: original search_icon must exist exactly once and remain hidden')
if len(floating_views) != 1 or floating_views[0] not in list(check_root):
    raise SystemExit('main_activity.xml: floating_search_icon must exist exactly once as a direct CoordinatorLayout child')
if floating_views[0].attrib.get(ns + 'layout_gravity') != 'bottom|end':
    raise SystemExit('main_activity.xml: floating_search_icon has invalid gravity')
print("Applied Strato Mali library UI: single-tap launch, long-press game actions, removed featured action pills, header orientation toggle, and floating bottom-right search control.")
