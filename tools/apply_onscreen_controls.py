#!/usr/bin/env python3
"""Apply the Dimm in-game on-screen controller settings to the pinned Strato source."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

if len(sys.argv) != 2:
    raise SystemExit("usage: apply_onscreen_controls.py <strato-source-root>")

root = Path(sys.argv[1]).resolve()


def edit(relative: str, replacements: list[tuple[str, str]]) -> None:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Required source file missing: {relative}")
    data = path.read_text(encoding="utf-8")
    for old, new in replacements:
        count = data.count(old)
        if count != 1:
            raise SystemExit(f"{relative}: expected one exact patch anchor, found {count}: {old[:100]!r}")
        data = data.replace(old, new, 1)
    path.write_text(data, encoding="utf-8")


# Persistent global on-screen controller preferences.
edit("app/src/main/java/org/stratoemu/strato/settings/AppSettings.kt", [
    ("    var onScreenControlUseStickRegions by sharedPreferences(context, false)\n",
     "    var onScreenControlUseStickRegions by sharedPreferences(context, false)\n"
     "    var onScreenControlHidden by sharedPreferences(context, false)\n"
     "    var onScreenControlAutoHideSeconds by sharedPreferences(context, 0)\n")
])

# Keep the full-screen overlay interactive while fading its artwork. Touch activity
# restores the configured opacity and restarts the inactivity countdown.
edit("app/src/main/java/org/stratoemu/strato/input/onscreen/OnScreenControllerView.kt", [
    ("import android.graphics.PointF\n",
     "import android.graphics.PointF\n"
     "import android.os.Handler\n"
     "import android.os.Looper\n"),
    ("    private val joystickAnimators = mutableMapOf<JoystickButton, Animator?>()\n",
     "    private val joystickAnimators = mutableMapOf<JoystickButton, Animator?>()\n"
     "    private val autoHideHandler = Handler(Looper.getMainLooper())\n"
      "    private var autoHideDelayMs = 0L\n"
     "    private val autoHideRunnable = Runnable { setControlsVisible(false) }\n"
     "\n"
     "    fun configureDisplay(autoHideSeconds: Int, startHidden: Boolean) {\n"
     "        autoHideDelayMs = autoHideSeconds.coerceAtLeast(0) * 1000L\n"
     "        autoHideHandler.removeCallbacks(autoHideRunnable)\n"\n     "        animate().cancel()\n"\n     "        visibility = View.VISIBLE\n"\n     "        alpha = if (startHidden) 0f else 1f\n"
     "    }\n"
     "\n"
     "    fun updateAutoHideDelay(autoHideSeconds: Int) {\n"
     "        autoHideDelayMs = autoHideSeconds.coerceAtLeast(0) * 1000L\n"
     "        autoHideHandler.removeCallbacks(autoHideRunnable)\n"
     "    }\n"
     "\n"
     "    fun setControlsVisible(visible: Boolean) {\n"
     "        if (visibility == View.GONE) return\n"
     "        autoHideHandler.removeCallbacks(autoHideRunnable)\n"
     "        animate().cancel()\n"
     "        if (visible) visibility = View.VISIBLE\n"
     "        alpha = if (visible) 1f else 0f\n"
     "        if (visible) scheduleAutoHide()\n"
     "    }\n"
     "\n"
     "    fun toggleControlsVisibility() {\n"
     "        if (visibility == View.GONE) return\n"
     "        if (visibility == View.INVISIBLE) {\n"
     "            setControlsVisible(true)\n"
     "        } else {\n"
     "            setControlsVisible(alpha <= 0f)\n"
     "        }\n"
     "    }"
     "\n"
     "    private fun scheduleAutoHide() {\n"
     "        autoHideHandler.removeCallbacks(autoHideRunnable)\n"
     "        if (autoHideDelayMs > 0L)\n"
     "            autoHideHandler.postDelayed(autoHideRunnable, autoHideDelayMs)\n"
     "    }\n"
     "\n"
     "    private fun refreshControlVisibility(event: MotionEvent) {\n"
     "        if (alpha <= 0f) setControlsVisible(true)\n"
     "        if (event.actionMasked == MotionEvent.ACTION_UP || event.actionMasked == MotionEvent.ACTION_CANCEL)\n"
     "            scheduleAutoHide()\n"
     "    }\n"
     "\n"
     "    override fun onDetachedFromWindow() {\n"
     "        autoHideHandler.removeCallbacks(autoHideRunnable)\n"
     "        animate().cancel()\n"
     "        super.onDetachedFromWindow()\n"
     "    }\n"),
    ("    private val playingTouchHandler = OnTouchListener { _, event ->\n"
     "        var handled = false\n",
     "    private val playingTouchHandler = OnTouchListener { _, event ->\n"
     "        var handled = false\n"),
    ("        if (handled) {\n"
     "            invalidate()\n"
     "            return@OnTouchListener true\n"
     "        }\n",
     "        if (handled) {\n"
     "            refreshControlVisibility(event)\n"
     "            invalidate()\n"
     "            return@OnTouchListener true\n"
     "        }\n"),
    ("        handled.also { if (it) invalidate() }\n",
     "        handled.also { if (it) { refreshControlVisibility(event); invalidate() } }\n")
])

# Add the settings directly to Controller #1's on-screen controls section.
edit("app/src/main/java/org/stratoemu/strato/input/ControllerActivity.kt", [
    ("import android.view.KeyEvent\n",
     "import android.view.KeyEvent\n"
     "import android.widget.LinearLayout\n"
     "import android.widget.SeekBar\n"
     "import android.widget.TextView\n"),
    ("                items.add(ControllerCheckBoxViewItem(getString(R.string.osc_enable), oscSummary.invoke(appSettings.onScreenControl), appSettings.onScreenControl) { item, position ->\n"
     "                    item.summary = oscSummary.invoke(item.checked)\n"
     "                    appSettings.onScreenControl = item.checked\n"
     "                })\n",
     "                items.add(ControllerCheckBoxViewItem(getString(R.string.osc_enable), oscSummary.invoke(appSettings.onScreenControl), appSettings.onScreenControl) { item, position ->\n"
     "                    item.summary = oscSummary.invoke(item.checked)\n"
     "                    appSettings.onScreenControl = item.checked\n"
     "                })\n"
     "\n"
     "                items.add(ControllerCheckBoxViewItem(getString(R.string.osc_hide_on_start), getString(R.string.osc_hide_on_start_desc), appSettings.onScreenControlHidden) { item, _ ->\n"
     "                    appSettings.onScreenControlHidden = item.checked\n"
     "                })\n"
     "\n"
     "                items.add(ControllerViewItem(\n"
     "                    content = getString(R.string.osc_global_opacity),\n"
     "                    subContent = getString(R.string.osc_transparency_percent, (100 - appSettings.onScreenControlOpacity)),\n"
     "                    onClick = { showGlobalTransparencyDialog() }\n"
     "                ))\n"
     "\n"
     "                val autoHideOptions = intArrayOf(0, 5, 10, 15, 30, 60)\n"
     "                val autoHideLabels = arrayOf(\n"
     "                    getString(R.string.osc_auto_hide_off),\n"
     "                    getString(R.string.osc_auto_hide_seconds, 5),\n"
     "                    getString(R.string.osc_auto_hide_seconds, 10),\n"
     "                    getString(R.string.osc_auto_hide_seconds, 15),\n"
     "                    getString(R.string.osc_auto_hide_seconds, 30),\n"
     "                    getString(R.string.osc_auto_hide_seconds, 60)\n"
     "                )\n"
     "                items.add(ControllerViewItem(\n"
     "                    content = getString(R.string.osc_auto_hide),\n"
     "                    subContent = if (appSettings.onScreenControlAutoHideSeconds == 0) autoHideLabels[0] else getString(R.string.osc_auto_hide_seconds, appSettings.onScreenControlAutoHideSeconds),\n"
     "                    onClick = {\n"
     "                        val selectedIndex = autoHideOptions.indexOf(appSettings.onScreenControlAutoHideSeconds).coerceAtLeast(0)\n"
     "                        MaterialAlertDialogBuilder(this)\n"
     "                            .setTitle(R.string.osc_auto_hide)\n"
     "                            .setSingleChoiceItems(autoHideLabels, selectedIndex) { dialog, which ->\n"
     "                                appSettings.onScreenControlAutoHideSeconds = autoHideOptions[which]\n"
     "                                dialog.dismiss()\n"
     "                                update()\n"
     "                            }\n"
     "                            .setNegativeButton(R.string.cancel, null)\n"
     "                            .show()\n"
     "                    }\n"
     "                ))\n"),
    ("    /**\n"
     "     * This causes the input file to be synced when the activity has been paused\n",
     "    private fun showGlobalTransparencyDialog() {\n"
     "        val density = resources.displayMetrics.density\n"
     "        val valueLabel = TextView(this).apply {\n"
     "            textSize = 16f\n"
     "            text = getString(R.string.osc_transparency_percent, (100 - appSettings.onScreenControlOpacity))\n"
     "        }\n"
     "        val slider = SeekBar(this).apply {\n"
     "            max = 100\n"
     "            progress = (100 - appSettings.onScreenControlOpacity).coerceIn(0, 100)\n"
     "        }\n"
     "        slider.setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {\n"
     "            override fun onProgressChanged(seekBar: SeekBar?, progress: Int, fromUser: Boolean) {\n"
     "                valueLabel.text = getString(R.string.osc_transparency_percent, progress)\n"
     "            }\n"
     "            override fun onStartTrackingTouch(seekBar: SeekBar?) {}\n"
     "            override fun onStopTrackingTouch(seekBar: SeekBar?) {}\n"
     "        })\n"
     "        val content = LinearLayout(this).apply {\n"
     "            orientation = LinearLayout.VERTICAL\n"
     "            setPadding((24 * density).toInt(), (8 * density).toInt(), (24 * density).toInt(), 0)\n"
     "            addView(valueLabel, LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT))\n"
     "            addView(slider, LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT))\n"
     "        }\n"
     "        MaterialAlertDialogBuilder(this)\n"
     "            .setTitle(R.string.osc_global_opacity)\n"
     "            .setView(content)\n"
     "            .setPositiveButton(R.string.confirm) { _, _ ->\n"
     "                appSettings.onScreenControlOpacity = 100 - slider.progress\n"
     "                update()\n"
     "            }\n"
     "            .setNegativeButton(R.string.cancel, null)\n"
     "            .show()\n"
     "    }\n"
     "\n"
     "    /**\n"
     "     * This causes the input file to be synced when the activity has been paused\n")
])

# Apply the selected opacity and auto-hide delay to the live overlay, and expose
# controller settings in the in-game navigation drawer.
edit("app/src/main/java/org/stratoemu/strato/EmulationActivity.kt", [
    ("            vibrator = builtinVibrator\n"
     "            controllerType = inputHandler.getFirstControllerType()\n",
     "            vibrator = builtinVibrator\n"
     "            configureDisplay(appSettings.onScreenControlAutoHideSeconds, appSettings.onScreenControlHidden)\n"
     "            controllerType = inputHandler.getFirstControllerType()\n"),
    ("        binding.onScreenControllerView.isInvisible = isControllerConnected()\n",
     "        binding.onScreenControllerView.isInvisible = isControllerConnected()\n"),
    ("            setOnClickListener { binding.onScreenControllerView.isInvisible = !binding.onScreenControllerView.isInvisible }\n",
     "            setOnClickListener { binding.onScreenControllerView.toggleControlsVisibility() }\n"),
    ("    override fun onResume() {\n"
     "        super.onResume()\n",
     "    override fun onResume() {\n"
     "        super.onResume()\n"
     "        binding.onScreenControllerView.apply {\n"
     "            isGone = controllerType == ControllerType.None || !appSettings.onScreenControl\n"
     "            hapticFeedback = appSettings.onScreenControl && appSettings.onScreenControlFeedback\n"
     "            recenterSticks = appSettings.onScreenControlRecenterSticks\n"
     "            stickRegions = appSettings.onScreenControlUseStickRegions\n"
     "            globalOpacityPercent = appSettings.onScreenControlOpacity\n"
     "            updateAutoHideDelay(appSettings.onScreenControlAutoHideSeconds)\n"
     "            isInvisible = isControllerConnected()\n"
     "        }\n"
     "        binding.onScreenControllerToggle.isGone = binding.onScreenControllerView.isGone\n"),
    ("                R.id.menu_controls -> {\n"
     "                    selected.isChecked = !selected.isChecked\n"
     "                    binding.onScreenControllerView.isInvisible = !selected.isChecked\n"
     "                }\n",
     "                R.id.menu_controls -> {\n"
     "                    selected.isChecked = !selected.isChecked\n"
     "                    binding.onScreenControllerView.setControlsVisible(selected.isChecked)\n"
     "                }\n"
     "                R.id.menu_controller_settings -> {\n"
     "                    startActivity(Intent(this, org.stratoemu.strato.input.ControllerActivity::class.java).putExtra(\"index\", 0))\n"
     "                }\n")
])

edit("app/src/main/res/values/strings.xml", [
    ('<string name="osc">On-Screen Controls</string>',
     '<string name="osc">Configurações do controle</string>')
])

edit("app/src/main/res/menu/emulation_menu.xml", [
    ("    </group>\n    <item android:id=\"@+id/menu_exit\" android:title=\"@string/emulation_exit\" />",
     "    </group>\n"
     "    <item android:id=\"@+id/menu_controller_settings\" android:title=\"@string/menu_controller_settings\" />\n"
     "    <item android:id=\"@+id/menu_exit\" android:title=\"@string/emulation_exit\" />")
])

# Keep the requested terminology consistent in the controller page and add
# localized resource keys without changing upstream resource IDs.
resources = root / "app/src/main/res/values/dimm_onscreen_controls.xml"
if resources.exists():
    raise SystemExit("Refusing to overwrite app/src/main/res/values/dimm_onscreen_controls.xml")
resources.write_text("""<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="menu_controller_settings">Configurações do controle</string>
    <string name="osc_hide_on_start">Esconder controle ao iniciar</string>
    <string name="osc_hide_on_start_desc">Inicia o jogo com os controles ocultos. Use o botão flutuante para exibi-los novamente.</string>
    <string name="osc_global_opacity">Transparência dos controles</string>
    <string name="osc_transparency_percent">%1$d%%</string>
    <string name="osc_auto_hide">Tempo para esconder automaticamente</string>
    <string name="osc_auto_hide_off">Desativado</string>
    <string name="osc_auto_hide_seconds">%1$d segundos</string>
</resources>
""", encoding="utf-8")

print("Applied in-game controller settings: global transparency, start-hidden toggle, inactivity auto-hide, touch-to-reveal and drawer shortcut.")
