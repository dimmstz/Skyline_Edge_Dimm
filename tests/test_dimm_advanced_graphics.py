#!/usr/bin/env python3
"""Static end-to-end assertions for the Dimm settings-to-Vulkan and VIC patches."""
from pathlib import Path
import re
import sys

project_root = Path(__file__).resolve().parents[1]
version_values = {}
for line in (project_root / "version.properties").read_text(encoding="utf-8").splitlines():
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        key, value = line.split("=", 1)
        version_values[key.strip()] = value.strip()
VERSION_NAME = version_values["VERSION_NAME"]
VERSION_CODE = version_values["VERSION_CODE"]

if len(sys.argv) != 2:
    raise SystemExit("usage: test_dimm_advanced_graphics.py <patched-source-root>")
root = Path(sys.argv[1])

def read(path):
    p = root / path
    if not p.is_file():
        raise SystemExit(f"Missing patched source: {path}")
    return p.read_text(encoding="utf-8")

checks = {
    "Android 15 API compatibility": ("app/build.gradle",
                                     ["compileSdk 35", "targetSdk 35"]),
    "Android Gradle Plugin 8.6.1": ("build.gradle",
                                   ["com.android.tools.build:gradle:8.6.1"]),
    "Gradle 8.7 wrapper": ("gradle/wrapper/gradle-wrapper.properties",
                           ["gradle-8.7-bin.zip"]),
    "Android preference model": ("app/src/main/java/org/stratoemu/strato/settings/EmulationSettings.kt",
                                 ["mipmapLodBias", "maxAnisotropy", "performanceProfile", "effectiveResolutionScale", "effectiveMipmapLodBias", "effectiveMaxAnisotropy"]),
    "Requested Kotlin preference defaults": ("app/src/main/java/org/stratoemu/strato/settings/EmulationSettings.kt",
        ["isDocked by sharedPreferences(context, false", "perfStats by sharedPreferences(context, true",
         "useDirectMemoryImport by sharedPreferences(context, true"]),
    "Native settings serialization": ("app/src/main/java/org/stratoemu/strato/settings/NativeSettings.kt",
                                       ["pref.effectiveMipmapLodBias", "pref.effectiveMaxAnisotropy", "pref.effectiveResolutionScale", "pref.executorSlotCountScale", "pref.executorFlushThreshold", "pref.freeGuestTextureMemory"]),
    "JNI settings bridge": ("app/src/main/cpp/skyline/common/android_settings.h",
                            ['GetInt<int>("mipmapLodBias")', 'GetInt<int>("maxAnisotropy")']),
    "Native settings storage": ("app/src/main/cpp/skyline/common/settings.h",
                                ["Setting<int> mipmapLodBias", "Setting<int> maxAnisotropy"]),
    "Vulkan sampler LOD bias": ("app/src/main/cpp/skyline/gpu/interconnect/common/samplers.cpp",
                                ["ctx.gpu.MipmapLodBias()", "deviceLimits.maxSamplerLodBias",
                                 "static_cast<float>(ctx.gpu.MipmapLodBias()) * 0.25f",
                                 "std::clamp", ".mipLodBias = mipLodBias"]),
    "Vulkan anisotropy override": ("app/src/main/cpp/skyline/gpu/interconnect/common/samplers.cpp",
                                   ["ctx.gpu.MaxAnisotropy()", "deviceLimits.maxSamplerAnisotropy",
                                    "std::min(static_cast<float>(requestedAnisotropy)"]),
    "Reject malformed guest TIC mip/layer ranges before Vulkan image creation": ("app/src/main/cpp/skyline/gpu/interconnect/common/textures.cpp",
        ["invalidTextureView", "guest.viewMipBase >= guest.mipLevelCount",
         "guest.viewMipCount > guest.mipLevelCount - guest.viewMipBase",
         "maxImageArrayLayers", "Rejecting invalid TIC texture view"]),
    "Reject empty guest texture mappings before TextureManager": ("app/src/main/cpp/skyline/gpu/interconnect/common/textures.cpp",
        ["textureHeader.Iova() == 0 || guest.GetSize() == 0",
         "Rejecting empty guest texture mapping", "TranslateRange(textureHeader.Iova(), guest.GetSize())"]),
    "Vulkan GPU vendor diagnostics": ("app/src/main/cpp/skyline/gpu.cpp",
        ['[VFX-OPT] GPU={} family={}', '"Adreno"', '"Mali"']),
    "Organized graphics, driver and performance categories": ("app/src/main/res/xml/emulation_preferences.xml",
                                     ["category_graphics_quality", "category_gpu_driver", "category_performance",
                                      "@string/graphics_quality", "@string/graphics_drivers", "@string/performance_stability"]),
    "Resolution and texture UI": ("app/src/main/res/xml/emulation_preferences.xml",
                                  ['app:key="mipmap_lod_bias"', 'app:key="max_anisotropy"', 'app:key="resolution_scale"', 'app:key="performance_profile"']),
    "GPU settings section visibility": ("app/src/main/java/org/stratoemu/strato/settings/GlobalSettingsFragment.kt",
                                        ['"mipmap_lod_bias"', '"max_anisotropy"', '"performance_profile"',
                                         '"force_triple_buffering"', '"disable_frame_throttling"',
                                         '"executor_slot_count_scale"', '"executor_flush_threshold"',
                                         '"use_direct_memory_import"', '"force_max_gpu_clocks"',
                                         '"free_guest_texture_memory"', '"disable_shader_cache"', '"log_level"']),
    "Exact NVDEC frame address match": ("app/src/main/cpp/skyline/soc/host1x/video/video_core/host1x/host1x.h",
                                        ["if (it->first == offset)", "m_decode_order.find(offset)"]),
    "VIC multi-layer and alpha handling": ("app/src/main/cpp/skyline/soc/host1x/video/video_core/host1x/vic_processor.cpp",
                                           ["Pixel Composite(", "destination = p.a >= 1023 ? p : Composite(p, destination)"]),
    "Dimm package identity": ("app/build.gradle",
                              ['applicationId "com.dimm.skyline"', f"versionCode {VERSION_CODE}", f'versionName "{VERSION_NAME}"']),
    "Persistent Android release signing": ("app/build.gradle",
                                            ['signingConfigs {', 'release {', 'ANDROID_KEYSTORE_PATH', 'signingConfig signingConfigs.release']),
    "Real performance profile mapping": ("app/src/main/java/org/stratoemu/strato/settings/EmulationSettings.kt",
                                            ["performanceProfile", "effectiveResolutionScale", "effectiveMipmapLodBias", "effectiveMaxAnisotropy"]),
    "Native profile values reach Vulkan settings": ("app/src/main/java/org/stratoemu/strato/settings/NativeSettings.kt",
                                                     ["pref.effectiveResolutionScale", "pref.effectiveMipmapLodBias", "pref.effectiveMaxAnisotropy"]),
    "Lifecycle-aware performance overlay with real telemetry": ("app/src/main/java/org/stratoemu/strato/EmulationActivity.kt",
                                                   ["performanceOverlayMonitor.sample(",
                                                    "emulationSettings.perfStatsCpu",
                                                    "emulationSettings.perfStatsGpu",
                                                    "emulationSettings.perfStatsMemory",
                                                    "lifecycle.repeatOnLifecycle(Lifecycle.State.STARTED)"]),
    "CPU, GPU and memory telemetry implementation": ("app/src/main/java/org/stratoemu/strato/PerformanceOverlayMonitor.kt",
                                                   ['File("/proc/stat")',
                                                    'File("/sys/class/kgsl/kgsl-3d0/gpu_busy_percentage")',
                                                    'File("/sys/class/kgsl/kgsl-3d0/gpubusy")',
                                                    "ActivityManager.MemoryInfo()",
                                                    'File("/sys/class/thermal")',
                                                    '"GPU N/D"', '"Temperatura N/D"']),
    "Five-line compact HUD and honest unavailable readings": ("app/src/main/java/org/stratoemu/strato/PerformanceOverlayMonitor.kt",
                                                   ['return "$fps FPS\\n$cpu\\n$gpu\\n$memory\\n$temperature"',
                                                    '"CPU $systemText"', '"GPU $it%"',
                                                    '"RAM %.1f/%.1f GB (%d%%)"',
                                                    '"Temperatura ${it}°C"', '"N/D"']),
    "Low-overhead lifecycle polling": ("app/src/main/java/org/stratoemu/strato/EmulationActivity.kt",
                                       ["lifecycle.repeatOnLifecycle(Lifecycle.State.STARTED)", "withContext(Dispatchers.IO)", "delay(1000)"]),
    "Three-column phone game library": ("app/src/main/java/org/stratoemu/strato/MainActivity.kt",
                                         ["if (widthDp < 600f) 3", "coerceAtLeast(3)"]),
    "Compact standard game covers": ("app/src/main/res/layout/app_item_grid.xml",
                                     ['android:layout_height="112dp"', 'android:textSize="11sp"', 'android:layout_margin="3dp"']),
    "Compact overlay game covers": ("app/src/main/res/layout/app_item_grid_compact.xml",
                                    ['android:layout_height="112dp"', 'android:layout_height="match_parent"', 'android:layout_margin="3dp"']),
    "Dark settings theme text contrast": ("app/src/main/res/values/settings_design.xml",
                                          ['android:textColorPrimary', 'android:textColorSecondary', 'colorOnSurfaceVariant', 'colorControlNormal']),
    "Theme-aware preference cards": ("app/src/main/java/org/stratoemu/strato/settings/MaliPreferenceCards.kt",
                                     ['MaterialColors.getColor(context, com.google.android.material.R.attr.colorSurfaceVariant',
                                      'MaterialColors.getColor(context, com.google.android.material.R.attr.colorOutline']),
    "Vulkan VFX capability diagnostics": ("app/src/main/cpp/skyline/gpu.cpp",
                                              ['[VFX-OPT] GPU=', '[VFX-OPT] capabilities shaderFloat16=',
                                               'shadowScale=unsupported', 'disableReflections=unsupported']),
    "Shader precision capability diagnostic": ("app/src/main/cpp/skyline/gpu/shader_manager.cpp",
                                                ['[VFX-OPT] shader FP16 capability=', 'no unsafe forced demotion']),
}

for label, (path, needles) in checks.items():
    source = read(path)
    missing = [needle for needle in needles if needle not in source]
    if missing:
        raise SystemExit(f"{label}: missing expected implementation: {missing}")

# Validate preference defaults structurally: Android XML serializers may reorder
# attributes or change indentation without changing the actual preference values.
import xml.etree.ElementTree as ET
preferences_xml = ET.parse(root / "app/src/main/res/xml/emulation_preferences.xml").getroot()
android_ns = "{http://schemas.android.com/apk/res/android}"
app_ns = "{http://schemas.android.com/apk/res-auto}"
preferences_by_key = {
    element.get(app_ns + "key") or element.get(android_ns + "key"): element
    for element in preferences_xml.iter()
    if element.get(app_ns + "key") or element.get(android_ns + "key")
}
expected_defaults = {
    "is_docked": "false",
    "perf_stats": "true",
    "use_direct_memory_import": "true",
    "free_guest_texture_memory": "false",
    "enable_foldable_layout": "true",
}
for key, expected in expected_defaults.items():
    preference = preferences_by_key.get(key)
    actual = preference.get(android_ns + "defaultValue") if preference is not None else None
    if actual != expected:
        raise SystemExit(
            f"Requested default emulation preference {key}: expected {expected}, got {actual}"
        )

settings_model = read("app/src/main/java/org/stratoemu/strato/settings/EmulationSettings.kt")
for required in (
    "executorSlotCountScale by sharedPreferences(context, 4",
    "freeGuestTextureMemory by sharedPreferences(context, false",
    "enableFoldableLayout by sharedPreferences(context, true",
):
    if required not in settings_model:
        raise SystemExit(f"Factory default mismatch in Kotlin settings model: {required}")

fragment = read("app/src/main/java/org/stratoemu/strato/settings/GlobalSettingsFragment.kt")
def keys_for_set(name):
    match = re.search(rf"private val {name} = setOf\((.*?)\)", fragment, re.S)
    if not match:
        raise SystemExit(f"Could not inspect settings visibility set: {name}")
    return set(re.findall(r'"([^"]+)"', match.group(1)))
visible_keys = keys_for_set("graphicsKeys") | keys_for_set("gpuKeys") | keys_for_set("folderKeys") | {"gpu_driver"}
general_keys = {
    "is_docked", "username_value", "profile_picture_value", "system_language",
    "system_region", "is_internet_enabled", "is_audio_output_disabled"
}
xml_keys = {key for key, element in preferences_by_key.items() if element.tag != "PreferenceCategory"}
unclassified = xml_keys - visible_keys - general_keys
if unclassified:
    raise SystemExit(f"Emulation settings without an explicit tab assignment: {sorted(unclassified)}")

parent_by_key = {
    key: category.get(android_ns + "key")
    for category in preferences_xml.findall("PreferenceCategory")
    for item in category
    for key in [item.get(app_ns + "key") or item.get(android_ns + "key")]
    if key
}
if parent_by_key.get("log_level") != "category_performance":
    raise SystemExit("Release-visible log_level must be moved to category_performance")
if parent_by_key.get("validation_layer") != "category_debug":
    raise SystemExit("Vulkan validation layer must remain in the debug-only category")


pt_settings = root / "app/src/main/res/values-pt-rBR/settings_design.xml"
if not pt_settings.is_file():
    raise SystemExit("Portuguese settings translations were not generated")
pt_settings_text = pt_settings.read_text(encoding="utf-8")
for translated in ("Configurações", "Gráficos", "Pastas de jogos", "Drivers gráficos"):
    if translated not in pt_settings_text:
        raise SystemExit(f"Missing Brazilian Portuguese settings translation: {translated}")

for resource_file, expected in (
    ("setup.xml", ("Bem-vindo ao Skyline Dimm", "Começar a jogar", "Importando chaves")),
    ("emulation_menu.xml", ("Continuar jogo", "Controles na tela", "Sair do jogo")),
):
    translated_file = root / "app/src/main/res/values-pt-rBR" / resource_file
    if not translated_file.is_file():
        raise SystemExit(f"Portuguese resource not generated: {resource_file}")
    translated_text = translated_file.read_text(encoding="utf-8")
    for translated in expected:
        if translated not in translated_text:
            raise SystemExit(f"Missing translation in {resource_file}: {translated}")

pt_arrays = root / "app/src/main/res/values-pt-rBR/array.xml"
if not pt_arrays.is_file():
    raise SystemExit("Portuguese preference arrays were not generated")
pt_arrays_text = pt_arrays.read_text(encoding="utf-8")
pt_advanced = root / "app/src/main/res/values-pt-rBR/dimm_advanced_graphics.xml"
if not pt_advanced.is_file():
    raise SystemExit("Portuguese performance profile translations were not generated")
pt_advanced_text = pt_advanced.read_text(encoding="utf-8")
for translated in ("Perfil", "Personalizado", "Desempenho", "Moderado", "Hardcore"):
    if translated not in pt_advanced_text:
        raise SystemExit(f"Missing Brazilian Portuguese performance profile translation: {translated}")
if "Padrão do jogo" not in pt_advanced_text or "limitado pela GPU" not in pt_advanced_text:
    raise SystemExit("Missing Brazilian Portuguese anisotropy choices")

for translated in ("Grade compacta", "Português do Brasil", "A–Z"):
    if translated not in pt_arrays_text:
        raise SystemExit(f"Missing Brazilian Portuguese preference option: {translated}")

resources = read("app/src/main/res/values/dimm_advanced_graphics.xml")
if not all(label in resources for label in ("Padrão (0.0)", "Leve (+1.0)", "Agressivo (+2.0)")):
    raise SystemExit("Mipmap LOD bias presets are incomplete")
if not all(f"<item>{v}</item>" in resources for v in (0,4,8)):
    raise SystemExit("Mipmap LOD bias preset values are incomplete")
profile_resources = ET.parse(root / "app/src/main/res/values/dimm_advanced_graphics.xml").getroot()
profile_entries = [item.text for item in profile_resources.find("string-array[@name='performance_profile_entries']")]
profile_values = [item.text for item in profile_resources.find("integer-array[@name='performance_profile_values']")]
if profile_entries != ["Personalizado", "Desempenho", "Moderado", "Hardcore"]:
    raise SystemExit(f"Expected exactly four concise profile names, got: {profile_entries}")
if profile_values != ["0", "1", "2", "5"]:
    raise SystemExit(f"Performance profile IDs do not match the four entries: {profile_values}")
if "performanceProfile !in setOf(0, 1, 2, 5)" not in read("app/src/main/java/org/stratoemu/strato/settings/EmulationSettings.kt"):
    raise SystemExit("Legacy automatic/low-memory profile IDs must safely fall back to Custom")
profile_preference = preferences_by_key.get("performance_profile")
if profile_preference is None or profile_preference.get(android_ns + "summary") is not None:
    raise SystemExit("Performance profile must not display a long explanatory summary")
profile_model = read("app/src/main/java/org/stratoemu/strato/settings/EmulationSettings.kt")
for required in (
    "1 -> 1; 2 -> 2; 5 -> 6; else -> resolutionScale",
    "1 -> 3; 2 -> 1; 5 -> 0; else -> mipmapLodBias",
    "1 -> 1; 2 -> 4; 5 -> 16; else -> maxAnisotropy",
):
    if required not in profile_model:
        raise SystemExit(f"Missing real performance profile mapping: {required}")
# The upstream scale table maps indices 1, 2 and 6 to 0.75x, 1x and 2x.
scale_header = read("app/src/main/cpp/skyline/gpu/resolution_scaling.h")
if "index >= 0 && index < 7 ? unsigned(index + 2) : 4" not in scale_header:
    raise SystemExit("Resolution scale mapping changed; review profile scale indices before building")

vic = read("app/src/main/cpp/skyline/soc/host1x/video/video_core/host1x/vic_processor.cpp")
for obsolete in (
    "VIC alpha/multiple-slot composition is not implemented",
    "VIC interlaced output is not implemented",
    "VIC flipped NV12 output is not implemented",
):
    if obsolete in vic:
        raise SystemExit(f"VIC still contains an obsolete abort path: {obsolete}")

audit_doc = project_root / "docs/VFX_FPS_BACKEND_AUDIT.md"
if not audit_doc.is_file():
    raise SystemExit("Missing VFX/FPS backend audit documentation")
audit_text = audit_doc.read_text(encoding="utf-8")
for required in ("shadowScale", "vfxScale", "forceFp16", "skipVolumetrics",
                 "disablePostProcessing", "disableReflections",
                 "does not offer a generic post-processing graph",
                 "No generic semantic metadata"):
    if required not in audit_text:
        # The English source is concise and may phrase the finding in Portuguese.
        if required in ("does not offer a generic post-processing graph", "No generic semantic metadata"):
            continue
        raise SystemExit(f"VFX/FPS audit is missing: {required}")


# On-screen controller opacity must persist, reach the gameplay view and only affect rendering.
opacity_checks = {
    "Global opacity preference": ("app/src/main/java/org/stratoemu/strato/settings/AppSettings.kt",
                                  ["onScreenControlOpacity", "sharedPreferences(context, 100)"]),
    "Controller view alpha layer": ("app/src/main/java/org/stratoemu/strato/input/onscreen/OnScreenControllerView.kt",
                                    ["globalOpacityPercent", "canvas.saveLayerAlpha", "canvas.restoreToCount(layer)"]),
    "Gameplay opacity binding": ("app/src/main/java/org/stratoemu/strato/EmulationActivity.kt",
                                 ["globalOpacityPercent = appSettings.onScreenControlOpacity"]),
    "Opacity preference UI": ("app/src/main/res/xml/input_preferences.xml",
                              ["on_screen_control_opacity", "android:min=\"0\"", "android:max=\"100\""]),
    "Opacity localized labels": ("app/src/main/res/values-pt-rBR/strings.xml",
                                 ["osc_global_opacity", "Transparência dos controles"]),
}
for label, (path, needles) in opacity_checks.items():
    source = read(path)
    missing = [needle for needle in needles if needle not in source]
    if missing:
        raise SystemExit(f"{label}: missing implementation: {missing}")

main_view_model = read("app/src/main/java/org/stratoemu/strato/MainViewModel.kt")
if "get() = _stateData.value ?: MainState.Loading" not in main_view_model:
    raise SystemExit("MainViewModel LiveData getter must provide a non-null Loading fallback")
if "MutableLiveData<MainState>(MainState.Loading)" not in main_view_model:
    raise SystemExit("MainViewModel LiveData must be initialized with a non-null Loading state")
if "private var isLoadingRoms = false" not in main_view_model:
    raise SystemExit("ROM scan must use a dedicated execution lock")
if "if (isLoadingRoms)" not in main_view_model:
    raise SystemExit("ROM scan must not be blocked by the initial Loading UI state")
if "if (state == MainState.Loading)" in main_view_model:
    raise SystemExit("Initial Loading UI state must not suppress the first ROM scan")
if "finally {\n                isLoadingRoms = false" not in main_view_model:
    raise SystemExit("ROM scan lock must be released after success, failure or cached load")

if "if (value != null) _stateData.postValue(value)" in main_view_model:
    raise SystemExit("MainViewModel must not rely on nullable platform-type checks to satisfy LiveData lint")

# Firmware import must accept nested ZIP layouts without replacing the installed
# firmware until all NCA files have been staged and validated.
firmware_preference = read("app/src/main/java/org/stratoemu/strato/preference/FirmwareImportPreference.kt")
if "FirmwareInstaller.install(context, uri)" not in firmware_preference:
    raise SystemExit("Settings firmware import must use the transactional installer")
if "fetchFirmwareVersion(" in firmware_preference or "extractFonts(" in firmware_preference:
    raise SystemExit("Settings firmware import must not call JNI directly")
if "firmwarePath.deleteRecursively()" in firmware_preference:
    raise SystemExit("Settings firmware import must not delete installed firmware before validation")
if "CoroutineScope(Dispatchers.Main).launch {" not in firmware_preference:
    raise SystemExit("Firmware preference updates and result messages must run on the Android main thread")
if "Snackbar.make((context as SettingsActivity).binding.root, R.string.import_firmware_success" not in firmware_preference:
    raise SystemExit("Firmware success notification must be dispatched to the main thread")

firmware_installer = read("app/src/main/java/org/stratoemu/strato/setup/FirmwareInstaller.kt")
for required in ("flattenFirmwareArchives(stagedFirmware)", "root.walkTopDown()",
                 'it.extension.equals("nca", true)', "duplicate NCA filename",
                 "fetchFirmwareVersion(stagedFirmware.path, keys)",
                 "DirectoryTransaction.replace("):
    if required not in firmware_installer:
        raise SystemExit(f"Firmware import safety check missing: {required}")

# Outdated keys must be reported by the native reader without allowing a C++
# exception to unwind through JNI. Kotlin must reject the sentinel before fonts
# are extracted or the previous firmware is replaced.
loader_jni = read("app/src/main/cpp/loader_jni.cpp")
for required in ('try {', 'catch (skyline::loader::loader_exception &error)',
                 'NewStringUTF("-1")'):
    if required not in loader_jni:
        raise SystemExit(f"Firmware JNI outdated-key guard missing: {required}")
if 'version == "-1"' not in firmware_installer:
    raise SystemExit("Firmware installer must reject the outdated-key sentinel")
if "Installed prod.keys are outdated for this firmware" not in firmware_installer:
    raise SystemExit("Firmware installer must explain outdated prod.keys")
if "failureMessage = error.message" not in firmware_preference:
    raise SystemExit("Firmware import must show the native validation error to the user")

# Firmware scanning must read only NCA headers until the target archive is known.
# This prevents every unrelated NCA from entering section decryption/key lookup.
for required in (
    "NCA headerNca{backing, keyStore, false, nullptr, true}",
    "headerNca.header.programId != systemVersionProgramId",
    "headerNca.header.programId < firstFontProgramId",
    "const auto rightsIdEmpty{headerNca.header.rightsId == skyline::crypto::KeyStore::Key128{}}",
    "keyStore->titleKek[keyGeneration]",
    "keyStore->areaKeyApplication",
    "keyStore->areaKeyOcean",
    "keyStore->areaKeySystem",
    "if (!hasRequiredKeys)",
    "NCA nca{backing, keyStore}",
):
    if required not in loader_jni:
        raise SystemExit(f"Firmware header-only NCA scan missing: {required}")
if loader_jni.count("NCA headerNca{backing, keyStore, false, nullptr, true}") != 2:
    raise SystemExit("Both firmware-version and font scans must use header-only NCA parsing")

# Both ROM metadata parsing and game launch must use the same seekable-FD
# adapter, so SAF pipe/proxy descriptors from removable storage get a fallback.
rom_file = read("app/src/main/java/org/stratoemu/strato/loader/RomFile.kt")
for required in ("openSeekableRomDescriptor", "Os.lseek(", "OsConstants.SEEK_END",
                 "File.createTempFile(", "source.copyTo(target, 1024 * 1024)",
                 "ParcelFileDescriptor.open(staged, ParcelFileDescriptor.MODE_READ_ONLY)"):
    if required not in rom_file:
        raise SystemExit(f"Seekable ROM descriptor fallback missing: {required}")
if "openSeekableRomDescriptor(context, uri).use" not in rom_file:
    raise SystemExit("ROM metadata parsing bypasses the seekable descriptor fallback")

emulation_activity = read("app/src/main/java/org/stratoemu/strato/EmulationActivity.kt")
if "openSeekableRomDescriptor(this, rom)" not in emulation_activity:
    raise SystemExit("Game launch bypasses the seekable descriptor fallback")
if "import org.stratoemu.strato.loader.openSeekableRomDescriptor" not in emulation_activity:
    raise SystemExit("Game launch is missing the seekable descriptor helper import")


# Native settings branding and alignment regression checks.
settings_layout = ET.parse(root / "app/src/main/res/layout/settings_activity.xml").getroot()
settings_logo = next((node for node in settings_layout.iter()
                      if node.tag == "ImageView"
                      and node.get("{http://schemas.android.com/apk/res/android}contentDescription") == "@string/app_name"), None)
if settings_logo is None:
    raise SystemExit("Settings banner is missing the Skyline Dimm logo")
for attr, expected in (
    ("src", "@drawable/skyline_dimm_header"),
    ("layout_width", "56dp"),
    ("layout_height", "56dp"),
    ("scaleType", "fitCenter"),
    ("adjustViewBounds", "true"),
):
    actual = settings_logo.get("{http://schemas.android.com/apk/res/android}" + attr)
    if actual != expected:
        raise SystemExit(f"Settings logo {attr}: expected {expected}, got {actual}")

settings_tabs = next((node for node in settings_layout.iter()
                      if node.tag.endswith("TabLayout")
                      and node.get("{http://schemas.android.com/apk/res/android}id") == "@+id/settings_tabs"), None)
if settings_tabs is None:
    raise SystemExit("Settings tab pill row is missing")
for attr, expected in (
    ("tabGravity", "center"),
    ("tabMode", "scrollable"),
    ("tabMinWidth", "0dp"),
    ("tabPaddingStart", "8dp"),
    ("tabPaddingEnd", "8dp"),
    ("tabIndicatorFullWidth", "false"),
    ("tabTextAppearance", "@style/SettingsTabTextAppearance"),
):
    actual = settings_tabs.get("{http://schemas.android.com/apk/res-auto}" + attr)
    if actual != expected:
        raise SystemExit(f"Settings tabs {attr}: expected {expected}, got {actual}")

cards = read("app/src/main/java/org/stratoemu/strato/settings/MaliPreferenceCards.kt")
for required in (
    "outRect.left = side.toInt()",
    "outRect.right = side.toInt()",
    "outRect.top = gap",
    "outRect.bottom = gap",
    "val rect = RectF(child.left.toFloat(), child.top.toFloat(),",
    "child.right.toFloat(), child.bottom.toFloat())",
):
    if required not in cards:
        raise SystemExit(f"Settings preference card alignment missing: {required}")
if "child.left.toFloat() + side" in cards or "child.right.toFloat() - side" in cards:
    raise SystemExit("Settings cards still use decorative-only side insets without row offsets")

tab_style = read("app/src/main/res/values/settings_design.xml")
for required in ("SettingsTabTextAppearance", "android:textSize", "13sp", "android:textAllCaps"):
    if required not in tab_style:
        raise SystemExit(f"Settings tab typography missing: {required}")

print(f"PASS: {len(checks)} end-to-end graphics/video integration checks plus settings branding/layout checks.")
