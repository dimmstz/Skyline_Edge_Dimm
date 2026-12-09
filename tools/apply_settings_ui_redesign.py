#!/usr/bin/env python3
"""Apply the compact, consistent Skyline Dimm settings UI to the pinned Android source."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

if len(sys.argv) != 2:
    raise SystemExit("usage: apply_settings_ui_redesign.py <strato-source-root>")
root = Path(sys.argv[1]).resolve()

def replace_once(relative: str, old: str, new: str) -> None:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Required UI source missing: {relative}")
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{relative}: expected one UI patch anchor, found {count}: {old[:100]!r}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

# Compact brand header and give the category description its own restrained surface.
layout_path = root / "app/src/main/res/layout/settings_activity.xml"
tree = ET.parse(layout_path)
ET.register_namespace("android", "http://schemas.android.com/apk/res/android")
ET.register_namespace("app", "http://schemas.android.com/apk/res-auto")
A = "{http://schemas.android.com/apk/res/android}"
P = "{http://schemas.android.com/apk/res-auto}"
root_layout = tree.getroot()

header_card = next((e for e in root_layout.iter("com.google.android.material.card.MaterialCardView")
                    if e.find(".//ImageView") is not None), None)
if header_card is None:
    raise SystemExit("Settings brand header card was not found")
header_card.set(A + "layout_marginTop", "8dp")
header_card.set(A + "layout_marginBottom", "10dp")
header_card.set(P + "cardCornerRadius", "20dp")
header_inner = header_card.find("LinearLayout")
if header_inner is None:
    raise SystemExit("Settings brand header content was not found")
header_inner.set(A + "paddingHorizontal", "18dp")
header_inner.set(A + "paddingVertical", "12dp")
logo = header_inner.find("ImageView")
logo.set(A + "layout_width", "56dp")
logo.set(A + "layout_height", "56dp")
brand_title = header_inner.find("TextView")
brand_title.set(A + "layout_marginStart", "12dp")
brand_title.set(A + "textSize", "23sp")

tabs = root_layout.find(".//com.google.android.material.tabs.TabLayout")
if tabs is None:
    raise SystemExit("Settings category tabs were not found")
tabs.set(A + "layout_height", "56dp")
tabs.set(A + "paddingLeft", "10dp")
tabs.set(A + "paddingRight", "10dp")
tabs.set(P + "tabMode", "scrollable")
tabs.set(P + "tabGravity", "center")
tabs.set(P + "tabMinWidth", "0dp")
tabs.set(P + "tabPaddingStart", "12dp")
tabs.set(P + "tabPaddingEnd", "12dp")
tabs.set(P + "tabIconTint", "@color/settings_secondary_text")
tabs.set(P + "tabRippleColor", "@color/settings_tab_ripple")
tabs.set(P + "tabIndicatorFullWidth", "true")

description = next((e for e in root_layout.iter("TextView") if e.get(A + "id") == "@+id/section_description"), None)
if description is None:
    raise SystemExit("Settings category description was not found")
description.set(A + "paddingLeft", "16dp")
description.set(A + "paddingRight", "16dp")
description.set(A + "paddingTop", "12dp")
description.set(A + "paddingBottom", "12dp")
description.set(A + "layout_marginLeft", "16dp")
description.set(A + "layout_marginRight", "16dp")
description.set(A + "layout_marginTop", "8dp")
description.set(A + "layout_marginBottom", "8dp")
description.set(A + "background", "@drawable/mali_settings_description_background")
description.set(A + "textSize", "14sp")
description.set(A + "lineSpacingExtra", "2dp")
tree.write(layout_path, encoding="utf-8", xml_declaration=True)

# Make tab pills consistently sized and add recognizable system glyphs without
# changing tab order, section routing, search behavior or saved preferences.
replace_once(
    "app/src/main/java/org/stratoemu/strato/settings/SettingsActivity.kt",
    "            titles.forEachIndexed { index, title ->\n                binding.settingsTabs.addTab(binding.settingsTabs.newTab().setText(title), index == selected)\n            }",
    """            val tabIcons = listOf(
                android.R.drawable.ic_menu_view,
                android.R.drawable.ic_menu_manage,
                android.R.drawable.ic_menu_agenda,
                android.R.drawable.ic_menu_preferences,
                android.R.drawable.ic_menu_info_details
            )
            titles.forEachIndexed { index, title ->
                binding.settingsTabs.addTab(
                    binding.settingsTabs.newTab().setIcon(tabIcons[index]).setText(title),
                    index == selected
                )
            }"""
)

# Tighten card spacing, use theme-aware colors and avoid oversized outlines.
replace_once(
    "app/src/main/java/org/stratoemu/strato/settings/MaliPreferenceCards.kt",
    "    private val gap = (6 * density).toInt()\n    private val side = 12 * density\n    private val radius = 18 * density\n    private val fill = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = android.graphics.Color.rgb(15, 38, 77) }\n    private val stroke = Paint(Paint.ANTI_ALIAS_FLAG).apply {\n        color = android.graphics.Color.rgb(39, 101, 170)\n",
    """    private val gap = (4 * density).toInt()
    private val side = 14 * density
    private val radius = 16 * density
    private val fill = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = com.google.android.material.color.MaterialColors.getColor(
            context, com.google.android.material.R.attr.colorSurfaceVariant, android.graphics.Color.rgb(15, 38, 77)
        )
    }
    private val stroke = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = com.google.android.material.color.MaterialColors.getColor(
            context, com.google.android.material.R.attr.colorOutline, android.graphics.Color.rgb(39, 101, 170)
        )
"""
)

# Give preference rows a little more horizontal breathing room and stable card insets.
replace_once(
    "app/src/main/java/org/stratoemu/strato/settings/MaliPreferenceCards.kt",
    "            outRect.top = gap\n            outRect.bottom = gap",
    "            outRect.top = gap\n            outRect.bottom = gap\n            outRect.left = (2 * density).toInt()\n            outRect.right = (2 * density).toInt()"
)

# Add a dedicated low-contrast surface for the selected category summary.
drawable = root / "app/src/main/res/drawable/mali_settings_description_background.xml"
if drawable.exists():
    raise SystemExit("Refusing to overwrite mali_settings_description_background.xml")
drawable.write_text("""<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#10264A" />
    <corners android:radius="16dp" />
    <stroke android:width="1dp" android:color="#254D7D" />
</shape>
""", encoding="utf-8")

# Keep active and inactive pill states visually related, with a restrained ripple.
values = root / "app/src/main/res/values/settings_design.xml"
v_tree = ET.parse(values)
resources = v_tree.getroot()
if resources.find("color[@name='settings_tab_ripple']") is not None:
    raise SystemExit("Settings UI colors already contain settings_tab_ripple")
ET.SubElement(resources, "color", {"name": "settings_tab_ripple"}).text = "#332C9CFF"
ET.indent(v_tree, space="    ")
v_tree.write(values, encoding="utf-8", xml_declaration=True)

night = root / "app/src/main/res/values-night/settings_design.xml"
n_tree = ET.parse(night)
n_resources = n_tree.getroot()
ET.SubElement(n_resources, "color", {"name": "settings_tab_ripple"}).text = "#332C9CFF"
ET.indent(n_tree, space="    ")
n_tree.write(night, encoding="utf-8", xml_declaration=True)

print("PASS: compact settings header, icon tabs, responsive pill spacing, description surface and tighter theme-aware cards.")
