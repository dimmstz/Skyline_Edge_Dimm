#!/usr/bin/env python3
"""Validate generated pt-BR Android resources, terminology and format arguments."""
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

if len(sys.argv) != 2:
    raise SystemExit("usage: test_pt_br_localization.py <strato-source-root>")

root = Path(sys.argv[1]).resolve()
base = root / "app/src/main/res/values"
locale = root / "app/src/main/res/values-pt-rBR"
if not locale.is_dir():
    raise SystemExit("Generated values-pt-rBR directory is missing")

def parse(path: Path):
    if not path.is_file():
        raise SystemExit(f"Required resource file missing: {path.relative_to(root)}")
    try:
        return ET.parse(path).getroot()
    except ET.ParseError as error:
        raise SystemExit(f"Invalid XML in {path.relative_to(root)}: {error}")

def strings_in(directory: Path):
    result = {}
    for path in sorted(directory.glob("*.xml")):
        tree = parse(path)
        for node in tree.findall("string"):
            name = node.get("name")
            if not name:
                continue
            if name in result:
                raise SystemExit(f"Duplicate string resource in {directory.name}: {name}")
            result[name] = "".join(node.itertext())
    return result

def placeholders(value: str):
    return sorted(re.findall(r"%(?:[0-9]+\$)?[0-9]*[sdif]", value))

base_strings = strings_in(base)
pt_strings = strings_in(locale)
missing = sorted(set(pt_strings) - set(base_strings))
if missing:
    raise SystemExit(f"pt-BR strings have no default resource: {missing}")

for name, translated in pt_strings.items():
    if placeholders(base_strings[name]) != placeholders(translated):
        raise SystemExit(
            f"Format arguments changed for {name}: "
            f"{placeholders(base_strings[name])} -> {placeholders(translated)}"
        )

english_required = {
    "use_docked": "Use Docked Mode",
    "handheld_enabled": "Emulates Handheld Mode.",
    "docked_enabled": "Emulates Docked Mode (console connected to a TV).",
}
for key, expected in english_required.items():
    if base_strings.get(key) != expected:
        raise SystemExit(f"English terminology changed for {key}: {base_strings.get(key)!r}")

required = {
    "use_docked": "Modo Docked (TV)",
    "handheld_enabled": "Handheld",
    "docked_enabled": "modo Docked",
    "prod_keys": "prod.keys",
    "title_keys": "title.keys",
    "executor_flush_threshold_desc": "latência",
    "perf_stats_gpu_desc": "N/D",
}
for key, fragment in required.items():
    if key not in pt_strings or fragment.casefold() not in pt_strings[key].casefold():
        raise SystemExit(f"Missing/incorrect pt-BR terminology for {key}: expected {fragment!r}")

# Validate translated arrays against the source array cardinality.
base_arrays = parse(base / "array.xml")
pt_arrays = parse(locale / "array.xml")
for source in base_arrays.findall("string-array"):
    name = source.get("name")
    translated = pt_arrays.find(f"string-array[@name='{name}']")
    if translated is not None and len(source) != len(translated):
        raise SystemExit(f"Array {name} changed item count: {len(source)} -> {len(translated)}")

locales_config = root / "app/src/main/res/xml/locales_config.xml"
if 'android:name="pt-BR"' not in locales_config.read_text(encoding="utf-8"):
    raise SystemExit("pt-BR is missing from locales_config.xml")

print(
    f"PASS: {len(pt_strings)} pt-BR strings, format placeholders, arrays, "
    "Docked/Handheld terminology and locale registration."
)
