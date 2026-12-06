#!/usr/bin/env python3
"""Static regression tests for Dimm's in-game on-screen controller settings."""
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
performance_monitor = read("app/src/main/java/org/stratoemu/strato/PerformanceOverlayMonitor.kt")
emulation_settings = read("app/src/main/java/org/stratoemu/strato/settings/EmulationSettings.kt")
performance_preferences = ET.parse(root / "app/src/main/res/xml/emulation_preferences.xml").getroot()
menu = ET.parse(root / "app/src/main/res/menu/emulation_menu.xml").getroot()

# Use the pre-existing persisted opacity preference. A second transparency
# preference would compete with the advanced-settings slider.
assert "onScreenControlOpacity" in app_settings
assert "onScreenControlHidden" in app_settings
assert "onScreenControlAutoHideSeconds" in app_settings
assert "onScreenControlTransparency" not in app_settings

# The overlay is hidden with alpha rather than INVISIBLE, so the existing floating
# toggle remains available and touch hit-testing is preserved.
for token in (
    "private val autoHideHandler = Handler(Looper.getMainLooper())",
    "visibility = View.VISIBLE",
    "alpha = if (startHidden) 0f else 1f",
    "configureDisplay(autoHideSeconds: Int, startHidden: Boolean)",
    "if (!startHidden) scheduleAutoHide()",
    "if (alpha > 0f) scheduleAutoHide()",
    "alpha = if (visible) 1f else 0f",
    "if (visibility == View.GONE) return",
    "if (visible) visibility = View.VISIBLE",
    "fun toggleControlsVisibility()",
    "fun updateAutoHideDelay(autoHideSeconds: Int)",
    "refreshControlVisibility(event)",
    "MotionEvent.ACTION_UP",
    "autoHideHandler.postDelayed(autoHideRunnable, autoHideDelayMs)",
    "autoHideHandler.removeCallbacks(autoHideRunnable)",
):
    if token not in controller_view:
        raise SystemExit(f"Missing controller runtime behavior: {token}")
assert "isInvisible = appSettings.onScreenControlHidden" not in emulation_activity
assert "isInvisible" not in controller_view, "Controller view must not depend on an unimported visibility extension"
assert controller_view.count("refreshControlVisibility(event)") == 2, "Only handled virtual-control touches should reveal/reset the overlay"
assert "appSettings.onScreenControlHidden || isControllerConnected()" not in emulation_activity
assert "onScreenControllerView.isInvisible = !binding.onScreenControllerView.isInvisible" not in emulation_activity

# The settings page controls the same opacity preference used by the renderer.
for token in (
    "showGlobalTransparencyDialog",
    "100 - appSettings.onScreenControlOpacity",
    "appSettings.onScreenControlOpacity = 100 - slider.progress",
    "osc_hide_on_start",
    "osc_auto_hide",
):
    if token not in controller_activity:
        raise SystemExit(f"Missing controller settings UI/binding: {token}")

assert "onScreenControlOpacity" in emulation_activity
assert "onScreenControlAutoHideSeconds" in emulation_activity
assert "updateAutoHideDelay(appSettings.onScreenControlAutoHideSeconds)" in emulation_activity
assert "globalOpacityPercent = appSettings.onScreenControlOpacity" in emulation_activity
assert "hapticFeedback = appSettings.onScreenControl && appSettings.onScreenControlFeedback" in emulation_activity
assert "recenterSticks = appSettings.onScreenControlRecenterSticks" in emulation_activity
assert "stickRegions = appSettings.onScreenControlUseStickRegions" in emulation_activity
assert "binding.onScreenControllerToggle.isGone = binding.onScreenControllerView.isGone" in emulation_activity
assert "isInvisible = isControllerConnected()" in emulation_activity
assert "toggleControlsVisibility()" in emulation_activity
assert "setControlsVisible(selected.isChecked)" in emulation_activity
assert "menu_controller_settings" in emulation_activity
assert emulation_activity.count("override fun onResume()") == 1

menu_ids = {
    item.attrib.get("{http://schemas.android.com/apk/res/android}id")
    for item in menu.iter("item")
}
assert "@+id/menu_controller_settings" in menu_ids
assert all(
    item.attrib.get("{http://schemas.android.com/apk/res/android}id") != "@+id/menu_controller_settings"
    for group in menu.iter("group") for item in group.iter("item")
), "Controller settings must not be checkable with gameplay toggles"

for key in (
    "menu_controller_settings", "osc_hide_on_start", "osc_hide_on_start_desc",
    "osc_global_opacity", "osc_transparency_percent", "osc_auto_hide",
    "osc_auto_hide_off", "osc_auto_hide_seconds",
):
    assert f'name="{key}"' in strings, f"Missing localized resource: {key}"
assert "botão flutuante" in strings.lower()

# Telemetry must use measured counters and expose unavailable GPU readings honestly.
for token in (
    'File("/proc/stat")',
    "Process.getElapsedCpuTime()",
    "Debug.getMemoryInfo(processMemory)",
    "ActivityManager.MemoryInfo()",
    "Debug.getNativeHeapAllocatedSize()",
    "runtime.totalMemory() - runtime.freeMemory()",
    "RAM PSS %.0f MB • heap Java %.0f MB • heap nativo %.0f MB",
    'File("/sys/class/kgsl/kgsl-3d0/gpubusy")',
    "GPU N/D (driver não expõe contador)",
    "busyDelta > totalDelta",
    "data class GpuSample(val source: String, val busy: Long, val total: Long)",
    "old.source != current.source",
    "SystemClock.uptimeMillis()",
    "private fun readThermalLine()",
    "manager.currentThermalStatus",
    "Térmico N/D",
    "sem temperatura em °C",
):
    assert token in performance_monitor, f"Missing real telemetry guard/source: {token}"
assert "gpu_busy_percentage" in performance_monitor
assert "gpu_frequency" not in performance_monitor.lower()
assert "SystemClock.elapsedRealtime()" not in performance_monitor
assert "HardwarePropertiesManager" not in performance_monitor, "Do not request privileged temperature access or mislabel denied data"
assert "getDeviceTemperatures" not in performance_monitor, "Do not expose temperature values without an authorized source"
assert "Process.getElapsedCpuTime()" in performance_monitor
assert "Runtime.getRuntime().availableProcessors()" in performance_monitor
for token in ("perfStatsCpu", "perfStatsGpu", "perfStatsMemory"):
    assert token in emulation_settings, f"Missing persisted telemetry setting: {token}"
assert "performanceOverlayMonitor.sample(" in emulation_activity
assert "emulationSettings.perfStatsCpu" in emulation_activity
assert "emulationSettings.perfStatsGpu" in emulation_activity
assert "emulationSettings.perfStatsMemory" in emulation_activity
preference_keys = {
    item.attrib.get("{http://schemas.android.com/apk/res-auto}key")
    for item in performance_preferences.iter()
}
assert {"perf_stats_cpu", "perf_stats_gpu", "perf_stats_memory"}.issubset(preference_keys)
for key in ("perf_stats_cpu", "perf_stats_gpu", "perf_stats_memory"):
    assert f'name="{key}"' in strings, f"Missing localized telemetry resource: {key}"

print("PASS: controller settings and measured CPU/GPU/memory telemetry are wired; inaccessible GPU counters remain N/D.")
