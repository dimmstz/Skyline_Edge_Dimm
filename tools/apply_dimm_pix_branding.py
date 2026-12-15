#!/usr/bin/env python3
"""Replace upstream support branding with Skyline Dimm Pix support."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

if len(sys.argv) != 2:
    raise SystemExit("usage: apply_dimm_pix_branding.py <strato-source-root>")
root = Path(sys.argv[1]).resolve()

def replace_once(path: Path, old: str, new: str):
    if not path.is_file():
        raise SystemExit(f"Required file missing: {path}")
    data = path.read_text(encoding="utf-8")
    count = data.count(old)
    if count != 1:
        raise SystemExit(f"{path.relative_to(root)}: expected one patch anchor, found {count}: {old[:100]!r}")
    path.write_text(data.replace(old, new, 1), encoding="utf-8")

main = root / "app/src/main/java/org/stratoemu/strato/MainActivity.kt"
source = main.read_text(encoding="utf-8")
source = source.replace("import android.graphics.Color\n", "import android.graphics.Bitmap\nimport android.graphics.Color\n")
source = source.replace("import android.view.View\n", "import android.view.View\nimport android.widget.ImageView\nimport android.content.ClipData\nimport android.content.ClipboardManager\nimport android.widget.Toast\n")
source = source.replace("import com.google.android.material.snackbar.Snackbar\n", "import com.google.android.material.snackbar.Snackbar\nimport com.google.zxing.BarcodeFormat\nimport com.google.zxing.qrcode.QRCodeWriter\n")
if "showKofiSupportDialog()" not in source:
    raise SystemExit("Original support dialog call not found")
source = source.replace("showKofiSupportDialog()", "showPixSupportDialog()", 1)
source = source.replace("private fun showKofiSupportDialog()", "private fun showPixSupportDialog()", 1)
start = source.index("    private fun showPixSupportDialog() {")
end = source.index("\n    private fun setAppListDecoration()", start)
new_function = r'''    private fun showPixSupportDialog() {
        val pixPayload = "00020101021126950014BR.GOV.BCB.PIX2573pix-qr.mercadopago.com/instore/ol/v2/ACzeYdm6HhM3K1kzfdCrLgPLNOammxPQ7YBJ5204000053039865802BR5916DIMM MULTIMARCAS6009SAO PAULO62080504mpis63042A77"
        val dialog = Dialog(this)
        dialog.setContentView(R.layout.dimm_pix_dialog)
        dialog.window?.setBackgroundDrawableResource(android.R.color.transparent)
        dialog.setCancelable(true)

        val matrix = QRCodeWriter().encode(pixPayload, BarcodeFormat.QR_CODE, 640, 640)
        val qrBitmap = Bitmap.createBitmap(matrix.width, matrix.height, Bitmap.Config.ARGB_8888)
        for (y in 0 until matrix.height) {
            for (x in 0 until matrix.width) {
                qrBitmap.setPixel(x, y, if (matrix[x, y]) Color.BLACK else Color.WHITE)
            }
        }
        dialog.findViewById<ImageView>(R.id.pix_qr_code).setImageBitmap(qrBitmap)
        dialog.findViewById<View>(R.id.pix_copy_button).setOnClickListener {
            val clipboard = getSystemService(CLIPBOARD_SERVICE) as ClipboardManager
            clipboard.setPrimaryClip(ClipData.newPlainText("Pix Skyline Dimm", pixPayload))
            Toast.makeText(this, R.string.dimm_pix_copied, Toast.LENGTH_SHORT).show()
        }
        dialog.findViewById<View>(R.id.pix_close_button).setOnClickListener { dialog.dismiss() }

        dialog.show()
        val screenWidth = resources.displayMetrics.widthPixels
        val maxWidth = (430 * resources.displayMetrics.density).toInt()
        val margins = (40 * resources.displayMetrics.density).toInt()
        dialog.window?.setLayout((screenWidth - margins).coerceAtMost(maxWidth).coerceAtLeast(1),
                                 WindowManager.LayoutParams.WRAP_CONTENT)
    }
'''
source = source[:start] + new_function + source[end:]
main.write_text(source, encoding="utf-8")

layout = root / "app/src/main/res/layout/dimm_pix_dialog.xml"
layout.write_text('''<?xml version="1.0" encoding="utf-8"?>
<ScrollView xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:fillViewport="false"
    android:background="@drawable/dimm_pix_dialog_background">

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:orientation="vertical"
        android:gravity="center_horizontal"
        android:padding="22dp">

        <TextView
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:gravity="center"
            android:text="💙"
            android:textSize="34sp" />

        <TextView
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="8dp"
            android:fontFamily="sans-serif-medium"
            android:gravity="center"
            android:text="@string/dimm_pix_title"
            android:textColor="#FFFFFFFF"
            android:textSize="23sp" />

        <TextView
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="10dp"
            android:gravity="center"
            android:lineSpacingExtra="4dp"
            android:text="@string/dimm_pix_message"
            android:textColor="#FFEAF3FF"
            android:textSize="14sp" />

        <ImageView
            android:id="@+id/pix_qr_code"
            android:layout_width="220dp"
            android:layout_height="220dp"
            android:layout_marginTop="18dp"
            android:padding="8dp"
            android:background="#FFFFFFFF"
            android:contentDescription="@string/dimm_pix_qr_description"
            android:scaleType="fitCenter" />

        <com.google.android.material.button.MaterialButton
            android:id="@+id/pix_copy_button"
            android:layout_width="match_parent"
            android:layout_height="52dp"
            android:layout_marginTop="18dp"
            android:text="@string/dimm_pix_copy"
            android:textAllCaps="false"
            android:textColor="#FF003071"
            android:textSize="15sp"
            app:backgroundTint="#FFFFFFFF"
            app:cornerRadius="24dp" />

        <com.google.android.material.button.MaterialButton
            android:id="@+id/pix_close_button"
            android:layout_width="match_parent"
            android:layout_height="48dp"
            android:layout_marginTop="7dp"
            android:text="@string/dimm_pix_close"
            android:textAllCaps="false"
            android:textColor="#FFFFFFFF"
            android:textSize="14sp"
            app:backgroundTint="#00255CE4"
            app:cornerRadius="24dp"
            app:strokeColor="#90BFEFFF"
            app:strokeWidth="1dp" />
    </LinearLayout>
</ScrollView>
''', encoding="utf-8")

drawable = root / "app/src/main/res/drawable/dimm_pix_dialog_background.xml"
drawable.write_text('''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <gradient android:angle="135" android:startColor="#0A1F50" android:centerColor="#1252BC" android:endColor="#1774FF" />
    <corners android:radius="28dp" />
    <stroke android:width="1dp" android:color="#649FEFFF" />
</shape>
''', encoding="utf-8")

# Replace the old Ko-fi resource names entirely and define the Pix strings in
# the default resource set so Android and the pt-BR overlay resolve them.
strings_file = root / "app/src/main/res/values/strings_mali_library.xml"
tree = ET.parse(strings_file)
resources = tree.getroot()
obsolete = {"mali_kofi_title", "mali_kofi_message", "mali_kofi_button",
            "mali_kofi_not_now", "mali_kofi_open_failed"}
for node in list(resources):
    if node.tag == "string" and node.attrib.get("name") in obsolete:
        resources.remove(node)
pix_strings = {
    "dimm_pix_title": "Support Skyline Dimm",
    "dimm_pix_message": "Support Skyline Dimm development with Pix. Scan the QR Code or copy the Pix code.",
    "dimm_pix_copy": "Copy Pix code",
    "dimm_pix_copied": "Pix code copied",
    "dimm_pix_qr_description": "Pix QR Code to support Skyline Dimm",
    "dimm_pix_close": "Close",
}
for key, value in pix_strings.items():
    node = resources.find(f"string[@name='{key}']")
    if node is None:
        node = ET.SubElement(resources, "string", {"name": key})
    node.text = value
ET.indent(tree, space="    ")
tree.write(strings_file, encoding="utf-8", xml_declaration=True)

gradle = root / "app/build.gradle"
replace_once(gradle, "    /* Other Java */\n", "    /* Other Java */\n    implementation 'com.google.zxing:core:3.5.3'\n")
# Install the actual Android adaptive launcher icon in the native Strato app.
# The manifest already references @drawable/logo_skyline; keep that contract and
# replace the upstream foreground artwork with the Skyline Dimm four-way icon.
res = root / "app/src/main/res"
adaptive = res / "drawable/logo_skyline.xml"
adaptive.write_text("""<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/logoBackground" />
    <foreground android:drawable="@drawable/skyline_dimm_foreground" />
</adaptive-icon>
""", encoding="utf-8")

foreground = res / "drawable/skyline_dimm_foreground.xml"
foreground.write_text("""<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:aapt="http://schemas.android.com/aapt"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <!-- Keep all four symbols inside Android's 66dp adaptive-icon safe zone. -->
    <group android:scaleX="0.72" android:scaleY="0.72" android:pivotX="54" android:pivotY="54">
        <path android:pathData="M54,8.5a18.5,18.5 0,1 0,0.1 0z">
            <aapt:attr name="android:fillColor">
                <gradient android:type="radial" android:centerX="62" android:centerY="17"
                    android:gradientRadius="29">
                    <item android:offset="0" android:color="#FFB8F5FF"/>
                    <item android:offset="0.42" android:color="#FF00D8F4"/>
                    <item android:offset="1" android:color="#FF0877E8"/>
                </gradient>
            </aapt:attr>
        </path>
        <path android:pathData="M27,35.5a18.5,18.5 0,1 0,0.1 0z">
            <aapt:attr name="android:fillColor">
                <gradient android:type="radial" android:centerX="19" android:centerY="28"
                    android:gradientRadius="30">
                    <item android:offset="0" android:color="#FFDCEBFF"/>
                    <item android:offset="0.48" android:color="#FF9BC8FF"/>
                    <item android:offset="1" android:color="#FF0877E8"/>
                </gradient>
            </aapt:attr>
        </path>
        <path android:pathData="M81,35.5a18.5,18.5 0,1 0,0.1 0z">
            <aapt:attr name="android:fillColor">
                <gradient android:type="radial" android:centerX="88" android:centerY="27"
                    android:gradientRadius="30">
                    <item android:offset="0" android:color="#FFE8FFFF"/>
                    <item android:offset="0.45" android:color="#FF75E9FF"/>
                    <item android:offset="1" android:color="#FF00A9E8"/>
                </gradient>
            </aapt:attr>
        </path>
        <path android:pathData="M54,62.5a18.5,18.5 0,1 0,0.1 0z">
            <aapt:attr name="android:fillColor">
                <gradient android:type="radial" android:centerX="44" android:centerY="70"
                    android:gradientRadius="31">
                    <item android:offset="0" android:color="#FFEAF1FF"/>
                    <item android:offset="0.48" android:color="#FF9FC9FF"/>
                    <item android:offset="1" android:color="#FF0877E8"/>
                </gradient>
            </aapt:attr>
        </path>
        <path android:fillColor="#FFFFFFFF"
            android:pathData="M54,17 L47,29 L61,29 Z M17,54 L29,47 L29,61 Z M91,54 L79,47 L79,61 Z M54,91 L47,79 L61,79 Z"/>
    </group>
</vector>
""", encoding="utf-8")

# Use an unscaled copy of the same mark in the in-app games header;
# only the adaptive launcher foreground is reduced to Android's safe zone.
header_foreground = res / "drawable/skyline_dimm_header.xml"
header_xml = foreground.read_text(encoding="utf-8")
header_xml = header_xml.replace(
    'android:scaleX="0.72" android:scaleY="0.72" android:pivotX="54" android:pivotY="54"',
    ''
)
header_foreground.write_text(header_xml, encoding="utf-8")

# Replace the actual app label and user-facing legacy branding strings.
base_strings = root / "app/src/main/res/values/strings.xml"
if not base_strings.is_file():
    raise SystemExit("Required app strings resource missing")
strings_tree = ET.parse(base_strings)
strings_root = strings_tree.getroot()
app_name = strings_root.find("string[@name='app_name']")
if app_name is None:
    raise SystemExit("app_name resource missing")
app_name.text = "Skyline Dimm"
for node in strings_root.findall("string"):
    if node.text:
        node.text = node.text.replace("Strato Mali", "Skyline Dimm")
ET.indent(strings_tree, space="    ")
strings_tree.write(base_strings, encoding="utf-8", xml_declaration=True)

manifest = root / "app/src/main/AndroidManifest.xml"
manifest_text = manifest.read_text(encoding="utf-8")
old_icon = '@drawable/strato_mali_launcher_exact'
new_icon = '@drawable/logo_skyline'
icon_count = manifest_text.count(old_icon)
if icon_count != 2:
    raise SystemExit(f"Expected exactly two native launcher icon references, found {icon_count}")
manifest_text = manifest_text.replace(old_icon, new_icon)
manifest.write_text(manifest_text, encoding="utf-8")
if not adaptive.is_file() or not foreground.is_file():
    raise SystemExit("Skyline Dimm adaptive launcher icon resources were not created")
# Reuse the exact same Skyline Dimm mark in the Settings banner.
# Use literal XML replacements rather than ElementTree so Android view-binding
# IDs, include tags and namespace declarations remain byte-for-byte intact.
settings_layout = res / "layout/settings_activity.xml"
replace_once(settings_layout,
    """                    <ImageView
                        android:layout_width="72dp"
                        android:layout_height="72dp"
                        android:contentDescription="@string/app_name"
                        android:src="@drawable/strato_mali_logo_transparent" />""",
    """                    <ImageView
                        android:layout_width="56dp"
                        android:layout_height="56dp"
                        android:adjustViewBounds="true"
                        android:contentDescription="@string/app_name"
                        android:padding="2dp"
                        android:scaleType="fitCenter"
                        android:src="@drawable/skyline_dimm_header" />""")
replace_once(settings_layout,
    """                app:tabMode="scrollable"
                app:tabGravity="start"
                app:tabTextColor="@color/settings_secondary_text"
                app:tabSelectedTextColor="@color/settings_on_container"
                app:tabIndicator="@drawable/mali_settings_tab_indicator"
                app:tabIndicatorGravity="stretch"
                app:tabIndicatorFullWidth="true"
                app:tabInlineLabel="true"
                app:tabMinWidth="80dp" />""",
    """                app:tabMode="scrollable"
                app:tabGravity="center"
                app:tabTextColor="@color/settings_secondary_text"
                app:tabSelectedTextColor="@color/settings_on_container"
                app:tabIndicator="@drawable/mali_settings_tab_indicator"
                app:tabIndicatorGravity="stretch"
                app:tabIndicatorFullWidth="false"
                app:tabInlineLabel="true"
                app:tabPaddingStart="8dp"
                app:tabPaddingEnd="8dp"
                app:tabMinWidth="0dp"
                app:tabTextAppearance="@style/SettingsTabTextAppearance" />""")
print("Applied Skyline Dimm Pix branding, shared Settings logo and centered settings tabs.")
