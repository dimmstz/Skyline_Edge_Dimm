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
     "        autoHideHandler.removeCallbacks(autoHideRunnable)\n"
     "        animate().cancel()\n"
     "        visibility = View.VISIBLE\n"
     "        alpha = if (startHidden) 0f else 1f\n"
     "        if (!startHidden) scheduleAutoHide()\n"
     "    }\n"
     "\n"
     "    fun updateAutoHideDelay(autoHideSeconds: Int) {\n"
     "        autoHideDelayMs = autoHideSeconds.coerceAtLeast(0) * 1000L\n"
     "        autoHideHandler.removeCallbacks(autoHideRunnable)\n"
     "        if (alpha > 0f) scheduleAutoHide()\n"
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
    ("import kotlinx.coroutines.launch\n", "import kotlinx.coroutines.launch\nimport kotlinx.coroutines.withContext\n"),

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


# Add real, permission-aware runtime telemetry to the existing in-game performance overlay.
edit("app/src/main/java/org/stratoemu/strato/settings/EmulationSettings.kt", [
    ("    var perfStats by sharedPreferences(context, true, prefName = prefName)\n",
     "    var perfStats by sharedPreferences(context, true, prefName = prefName)\n"
     "    var perfStatsCpu by sharedPreferences(context, true, prefName = prefName)\n"
     "    var perfStatsGpu by sharedPreferences(context, true, prefName = prefName)\n"
     "    var perfStatsMemory by sharedPreferences(context, true, prefName = prefName)\n")
])

# The graphics patch reorganizes this XML with ElementTree, so do not depend on
# whitespace-sensitive text anchors here. Insert telemetry preferences structurally.
preferences_path = root / "app/src/main/res/xml/emulation_preferences.xml"
ET.register_namespace("android", "http://schemas.android.com/apk/res/android")
ET.register_namespace("app", "http://schemas.android.com/apk/res-auto")
preferences_tree = ET.parse(preferences_path)
preferences_root = preferences_tree.getroot()
ANDROID_NS = "{http://schemas.android.com/apk/res/android}"
APP_NS = "{http://schemas.android.com/apk/res-auto}"
perf_nodes = [node for node in preferences_root.iter()
              if node.get(APP_NS + "key") == "perf_stats"]
if len(perf_nodes) != 1:
    raise SystemExit(f"Expected exactly one perf_stats preference, found {len(perf_nodes)}")
perf_node = perf_nodes[0]
parent = next((node for node in preferences_root.iter() if perf_node in list(node)), None)
if parent is None:
    raise SystemExit("Cannot locate parent category for perf_stats preference")
telemetry_preferences = (
    ("perf_stats_cpu", "@string/perf_stats_cpu", "@string/perf_stats_cpu_desc"),
    ("perf_stats_gpu", "@string/perf_stats_gpu", "@string/perf_stats_gpu_desc"),
    ("perf_stats_memory", "@string/perf_stats_memory", "@string/perf_stats_memory_desc"),
)
existing_keys = {node.get(APP_NS + "key") for node in preferences_root.iter()}
for key, title, summary in telemetry_preferences:
    if key in existing_keys:
        raise SystemExit(f"Refusing to duplicate preference: {key}")
insert_at = list(parent).index(perf_node) + 1
for key, title, summary in telemetry_preferences:
    preference = ET.Element("SwitchPreferenceCompat", {
        ANDROID_NS + "defaultValue": "true",
        ANDROID_NS + "dependency": "perf_stats",
        ANDROID_NS + "summary": summary,
        APP_NS + "key": key,
        APP_NS + "title": title,
    })
    parent.insert(insert_at, preference)
    insert_at += 1
ET.indent(preferences_tree, space="    ")
preferences_tree.write(preferences_path, encoding="utf-8", xml_declaration=True)

edit("app/src/main/java/org/stratoemu/strato/settings/GlobalSettingsFragment.kt", [
    ("    private val graphicsKeys = setOf(\"perf_stats\", \"max_refresh_rate\", \"orientation\", \"aspect_ratio\", \"resolution_scale\",\n",
     "    private val graphicsKeys = setOf(\"perf_stats\", \"perf_stats_cpu\", \"perf_stats_gpu\", \"perf_stats_memory\", \"max_refresh_rate\", \"orientation\", \"aspect_ratio\", \"resolution_scale\",\n")
])

edit("app/src/main/java/org/stratoemu/strato/EmulationActivity.kt", [
    ("    private val binding by lazy { EmuActivityBinding.inflate(layoutInflater) }\n",
     "    private val binding by lazy { EmuActivityBinding.inflate(layoutInflater) }\n"
     "    private val performanceOverlayMonitor by lazy { PerformanceOverlayMonitor(this) }\n"),
    ("        run {\n"
     "            if (emulationSettings.disableFrameThrottling)\n"
     "                binding.perfStats.setTextColor(getColor(R.color.colorPerfStatsSecondary))\n"
     "\n"
     "            binding.perfStats.apply {\n"
     "                postDelayed(object : Runnable {\n"
     "                    override fun run() {\n"
     "                        updatePerformanceStatistics()\n"
     "                        // We read the `VmRSS` value from the kernel\n"
     "                        ramUsage = File(\"/proc/self/statm\").readLines()[0].split(' ')[1].toLong() * 4096 / 1000000\n"
     "                        text = \"$fps FPS • $ramUsage MB\"\n"
     "                        postDelayed(this, 250)\n"
     "                    }\n"
     "                }, 250)\n"
     "            }\n"
     "        }\n",
     "        if (emulationSettings.disableFrameThrottling)\n"
     "            binding.perfStats.setTextColor(getColor(R.color.colorPerfStatsSecondary))\n"
     "        lifecycleScope.launch {\n"
     "            lifecycle.repeatOnLifecycle(Lifecycle.State.STARTED) {\n"
     "                kotlinx.coroutines.delay(500)\n"
     "                while (true) {\n"
     "                    if (!binding.perfStats.isGone) {\n"
     "                        updatePerformanceStatistics()\n"
     "                        val telemetry = withContext(Dispatchers.IO) {\n"
     "                            performanceOverlayMonitor.sample(\n"
     "                                emulationSettings.perfStatsCpu,\n"
     "                                emulationSettings.perfStatsGpu,\n"
     "                                emulationSettings.perfStatsMemory\n"
     "                            )\n"
     "                        }\n"
     "                        binding.perfStats.text = buildString {\n"
     "                            append(\"$fps FPS\")\n"
     "                            if (telemetry.isNotEmpty()) append('\\n').append(telemetry)\n"
     "                        }\n"
     "                    }\n"
     "                    kotlinx.coroutines.delay(1000)\n"
     "                }\n"
     "            }\n"
     "        }\n")
])

monitor_path = root / "app/src/main/java/org/stratoemu/strato/PerformanceOverlayMonitor.kt"
if monitor_path.exists():
    raise SystemExit("Refusing to overwrite PerformanceOverlayMonitor.kt")
monitor_path.write_text("""package org.stratoemu.strato

import android.app.ActivityManager
import android.content.Context
import android.os.Debug
import android.os.PowerManager
import android.os.Process
import android.os.SystemClock
import java.io.File
import java.util.Locale
import kotlin.math.roundToInt

/**
 * Reads only counters exposed to an ordinary Android app. Missing or protected
 * GPU counters are reported as unavailable; frequency is never presented as load.
 */
internal class PerformanceOverlayMonitor(context: Context) {
    private val appContext = context.applicationContext
    private var previousCpu: CpuTicks? = null
    private var previousProcessCpuMs = Process.getElapsedCpuTime()
    private var previousWallMs = SystemClock.uptimeMillis()
    private var previousGpu: GpuSample? = null

    private data class CpuTicks(val total: Long, val idle: Long)
    private data class GpuSample(val source: String, val busy: Long, val total: Long)

    fun sample(showCpu: Boolean, showGpu: Boolean, showMemory: Boolean): String {
        val lines = mutableListOf<String>()
        if (showCpu) lines += readCpuLine()
        if (showGpu) lines += readGpuLine()
        if (showMemory) lines += readMemoryLine()
        if (showCpu || showGpu || showMemory) lines += readThermalLine()
        return lines.joinToString("\\n")
    }

    private fun readCpuLine(): String {
        val systemLoad = runCatching {
            val fields = File("/proc/stat").useLines { seq ->
                seq.firstOrNull { it.startsWith("cpu ") }?.trim()?.split(Regex("\\\\s+"))
            } ?: return@runCatching null
            val values = fields.drop(1).map { it.toLong() }
            if (values.size < 4) return@runCatching null
            val current = CpuTicks(values.take(8).sum(), values[3] + (values.getOrNull(4) ?: 0L))
            val old = previousCpu
            previousCpu = current
            if (old == null) null else {
                val totalDelta = current.total - old.total
                val idleDelta = current.idle - old.idle
                if (totalDelta <= 0L || idleDelta < 0L) null
                else ((100.0 * (totalDelta - idleDelta) / totalDelta).coerceIn(0.0, 100.0)).roundToInt()
            }
        }.getOrNull()

        val nowWall = SystemClock.uptimeMillis()
        val nowProcess = Process.getElapsedCpuTime()
        val wallDelta = nowWall - previousWallMs
        val processDelta = nowProcess - previousProcessCpuMs
        previousWallMs = nowWall
        previousProcessCpuMs = nowProcess
        val appCores = if (wallDelta > 0L && processDelta >= 0L)
            (processDelta.toDouble() / wallDelta.toDouble()).coerceAtLeast(0.0)
        else null
        val coreCount = Runtime.getRuntime().availableProcessors().coerceAtLeast(1)
        val appCapacity = appCores?.let { (100.0 * it / coreCount).coerceIn(0.0, 100.0).roundToInt() }
        val systemText = systemLoad?.toString()?.plus("%") ?: "calculando"
        val appText = if (appCapacity != null && appCores != null)
            appCapacity.toString() + "% total (" + String.format(Locale.US, "%.2f", appCores) + " núcleos)"
        else "calculando"
        return "CPU sistema $systemText • app $appText"
    }

    private fun readGpuLine(): String {
        val direct = readDirectGpuPercent()
        val measured = direct ?: readGpuBusyDelta()
        return measured?.let { "GPU $it% (carga medida)" } ?: "GPU N/D (driver não expõe contador)"
    }

    private fun readDirectGpuPercent(): Int? {
        val file = File("/sys/class/kgsl/kgsl-3d0/gpu_busy_percentage")
        val value = runCatching {
            file.takeIf { it.canRead() }?.readText()?.trim()?.removeSuffix("%")?.toInt()
        }.getOrNull()
        return value?.takeIf { it in 0..100 }
    }

    private fun readGpuBusyDelta(): Int? {
        val candidates = mutableListOf<GpuSample>()
        val kgsl = File("/sys/class/kgsl/kgsl-3d0/gpubusy")
        runCatching {
            if (kgsl.canRead()) {
                val values = kgsl.readText().trim().split(Regex("\\\\s+")).map { it.toLong() }
                if (values.size >= 2) candidates += GpuSample(kgsl.absolutePath, values[0], values[1])
            }
        }
        runCatching {
            File("/sys/class/devfreq").listFiles().orEmpty()
                .filter { it.name.contains(Regex("gpu|kgsl|mali|adreno", RegexOption.IGNORE_CASE)) }
                .sortedBy { it.absolutePath }
                .forEach { directory ->
                    val busy = File(directory, "busy_time")
                    val total = File(directory, "total_time")
                    if (busy.canRead() && total.canRead()) {
                        val busyValue = busy.readText().trim().toLong()
                        val totalValue = total.readText().trim().toLong()
                        candidates += GpuSample(directory.absolutePath, busyValue, totalValue)
                    }
                }
        }
        val current = candidates.firstOrNull { it.busy >= 0L && it.total > 0L && it.busy <= it.total }
            ?: run { previousGpu = null; return null }
        val old = previousGpu
        previousGpu = current
        if (old == null || old.source != current.source) return null
        val busyDelta = current.busy - old.busy
        val totalDelta = current.total - old.total
        if (busyDelta < 0L || totalDelta <= 0L || busyDelta > totalDelta) return null
        return (100.0 * busyDelta / totalDelta).roundToInt().coerceIn(0, 100)
    }

    private fun readThermalLine(): String {
        val manager = appContext.getSystemService(Context.POWER_SERVICE) as? PowerManager
            ?: return "Térmico N/D"
        val status = runCatching { manager.currentThermalStatus }.getOrNull()
            ?: return "Térmico N/D"
        val label = when (status) {
            PowerManager.THERMAL_STATUS_NONE -> "normal"
            PowerManager.THERMAL_STATUS_LIGHT -> "leve"
            PowerManager.THERMAL_STATUS_MODERATE -> "moderado"
            PowerManager.THERMAL_STATUS_SEVERE -> "severo"
            PowerManager.THERMAL_STATUS_CRITICAL -> "crítico"
            PowerManager.THERMAL_STATUS_EMERGENCY -> "emergência"
            PowerManager.THERMAL_STATUS_SHUTDOWN -> "desligamento"
            else -> "desconhecido"
        }
        return "Estado térmico $label (sem temperatura em °C)"
    }

    private fun readMemoryLine(): String = runCatching {
        val processMemory = Debug.MemoryInfo()
        Debug.getMemoryInfo(processMemory)
        val appPssMb = processMemory.totalPss / 1024.0
        val runtime = Runtime.getRuntime()
        val javaHeapUsedMb = (runtime.totalMemory() - runtime.freeMemory()) / (1024.0 * 1024.0)
        val nativeHeapAllocatedMb = Debug.getNativeHeapAllocatedSize() / (1024.0 * 1024.0)
        val activityManager = appContext.getSystemService(Context.ACTIVITY_SERVICE) as ActivityManager
        val systemMemory = ActivityManager.MemoryInfo()
        activityManager.getMemoryInfo(systemMemory)
        val totalMb = systemMemory.totalMem / (1024.0 * 1024.0)
        val availableMb = systemMemory.availMem / (1024.0 * 1024.0)
        val usedMb = (totalMb - availableMb).coerceAtLeast(0.0)
        val usedPercent = if (totalMb > 0.0) (100.0 * usedMb / totalMb).roundToInt() else 0
        String.format(
            Locale.getDefault(),
            "RAM PSS %.0f MB • heap Java %.0f MB • heap nativo %.0f MB • sistema %.1f/%.1f GB (%d%%)",
            appPssMb, javaHeapUsedMb, nativeHeapAllocatedMb, usedMb / 1024.0, totalMb / 1024.0, usedPercent
        )
    }.getOrElse { "RAM N/D" }
}
""", encoding="utf-8")

resources = root / "app/src/main/res/values/dimm_onscreen_controls.xml"
resource_text = resources.read_text(encoding="utf-8")
resource_text = resource_text.replace(
    "</resources>",
    "    <string name=\"perf_stats_cpu\">Uso da CPU</string>\n"
    "    <string name=\"perf_stats_cpu_desc\">Mostra uso total do sistema e deste aplicativo, calculado por intervalos reais.</string>\n"
    "    <string name=\"perf_stats_gpu\">Uso da GPU</string>\n"
    "    <string name=\"perf_stats_gpu_desc\">Mostra a carga somente quando o driver expõe contadores legíveis; caso contrário, exibe N/D.</string>\n"
    "    <string name=\"perf_stats_memory\">Uso da memória</string>\n"
    "    <string name=\"perf_stats_memory_desc\">Mostra RAM PSS do aplicativo e memória usada do dispositivo.</string>\n"
    "</resources>"
)
resources.write_text(resource_text, encoding="utf-8")

print("Added permission-aware CPU, GPU and memory telemetry to the in-game overlay.")

print("Applied in-game controller settings: global transparency, start-hidden toggle, inactivity auto-hide, touch-to-reveal and drawer shortcut.")
