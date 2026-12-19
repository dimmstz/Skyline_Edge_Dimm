#!/usr/bin/env python3
"""Fast contract checks for the GitHub Actions release workflow."""
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
workflow = (root / ".github/workflows/android-build.yml").read_text(encoding="utf-8")
cleanup = (root / ".github/workflows/cleanup-actions.yml").read_text(encoding="utf-8")
readme = (root / "README.md").read_text(encoding="utf-8")
version = {}
for line in (root / "version.properties").read_text(encoding="utf-8").splitlines():
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        key, value = line.split("=", 1)
        version[key.strip()] = value.strip()

checks = {
    "all branches run CI": 'branches:\n      - "**"' in workflow,
    "pull requests trigger CI": re.search(r"(?m)^  pull_request:\s*$", workflow) is not None,
    "push and pull request runs have independent concurrency groups": "group: skyline-android-${{ github.repository }}-${{ github.event_name }}-${{ github.head_ref || github.ref_name }}" in workflow,
    "build is not excluded on pull requests": "if: ${{ github.ref_type != 'tag' }}" in workflow and "if: ${{ github.ref_type != 'tag' && github.event_name != 'pull_request' }}" not in workflow,
    "least-privilege default permissions": re.search(r"(?m)^permissions:\n  contents: read$", workflow) is not None,
    "PRs do not receive release signing secrets": "if: ${{ github.event_name != 'pull_request' }}" in workflow,
    "persistent signing status is exported": "persistent_signing: ${{ steps.signing.outputs.persistent }}" in workflow,
    "native emulator APK builds on branch pushes and pull requests": "if: ${{ github.event_name == 'push' || github.event_name == 'pull_request' || (github.event_name == 'workflow_dispatch' && inputs.build_reference_core) }}" in workflow,
    "native release publication requires persistent signing": "needs.reference-core-build.outputs.persistent_signing == 'true'" in workflow,
    "NDK installation retries corrupted downloads": 'NDK_VERSION="26.1.10909125"' in workflow and '"ndk;$NDK_VERSION"' in workflow and "for attempt in 1 2 3" in workflow and "clearing incomplete package data" in workflow,
    "release tag must match version name": '[[ "$RELEASE_TAG" == "v$VERSION_NAME" ]]' in workflow,
    "scaffold APK/AAB are never published as release assets": "SkylineDimm-Scaffold-release.apk" in workflow and "SkylineDimm-Scaffold-release.aab" in workflow and "publish-android-release" not in workflow,
    "APK alignment is checked": 'zipalign" -c -v 4 "$RELEASE_APK"' in workflow,
    "native APK ZIP integrity is checked": 'unzip -tq "$NATIVE_APK"' in workflow,
    "native APK minSdk and targetSdk are checked": "sdkVersion:'29'" in workflow and "targetSdkVersion:'35'" in workflow,
    "native package identity and safe release build are patched": 'applicationId "com.dimm.skyline"' in (root / "tools/apply_advanced_graphics.py").read_text(encoding="utf-8") and "debuggable false" in (root / "tools/apply_advanced_graphics.py").read_text(encoding="utf-8") and "signingConfigs.release" in (root / "tools/apply_advanced_graphics.py").read_text(encoding="utf-8"),
    "native APK ARM64 ABI is checked": "native-code: 'arm64-v8a'" in workflow,
    "native library ELF64/AArch64 machine is checked": 'machine != 183' in workflow and 'library[4] != 2' in workflow,
    "native APK is the only release package": "tag_name: ${{ needs.reference-core-build.outputs.release_tag }}" in workflow and "Publish native emulator release" in workflow and "SkylineDimm-M23-ARM64.apk" in workflow and "SkylineDimm-Scaffold-release.apk" not in workflow.split("  publish-native-release:", 1)[1],
    "scaffold AAB signature is checked in CI": "jarsigner -verify dist/SkylineDimm-Scaffold-release.aab" in workflow,
    "native APK has a 10 MiB minimum size guard": "APK_BYTES" in workflow and "10485760" in workflow,
    "native release job is self-contained after artifact download": "ANDROID_HOME/build-tools" not in workflow.split("  publish-native-release:", 1)[1],
    "cleanup runs scheduled and manually": "schedule:" in cleanup and "workflow_dispatch:" in cleanup,
    "cleanup keeps the newest 20 runs per branch": "KEEP_PER_BRANCH = 20" in cleanup,
    "cleanup deletes only workflow runs, not tags or releases": "github.rest.actions.deleteWorkflowRun" in cleanup and "deleteRef" not in cleanup and "deleteRelease" not in cleanup,
    "README documents any-branch CI": "Em todo push de branch" in readme,
    "README states scaffold is not integrated": "não comprova, por si só, que o scaffold" in readme,
}
failed = [name for name, passed in checks.items() if not passed]
for name, passed in checks.items():
    print(("PASS" if passed else "FAIL") + ": " + name)
if version.get("RELEASE_TAG") != "v" + version.get("VERSION_NAME", ""):
    failed.append("version.properties RELEASE_TAG matches VERSION_NAME")
    print("FAIL: version.properties RELEASE_TAG matches VERSION_NAME")
else:
    print("PASS: version.properties RELEASE_TAG matches VERSION_NAME")
if failed:
    raise SystemExit(f"{len(failed)} workflow contract check(s) failed")
print(f"PASS: {len(checks) + 1} workflow contract checks.")
