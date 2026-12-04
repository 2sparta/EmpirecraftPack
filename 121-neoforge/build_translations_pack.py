#!/usr/bin/env python3
"""Collect the pack's ru_ru mod translations into a 1.21.1 resource pack.

Source: /tmp/pf/builtin/translations/assets (unpacked empirecraft-pack-fixes).
Only namespaces that exist in the 1.21.1 mods are kept.
"""
import json
import os
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODS = ROOT / "mods"
SOURCE = Path(os.environ.get("TRANSLATIONS_SRC", "/tmp/pf/builtin/translations/assets"))
OUT = ROOT / "client" / "EmpireCraft-Translations-1.0.0-neoforge.zip"
PACK_FORMAT = 34


def mod_namespaces():
    found = set()
    for jar in MODS.glob("*.jar"):
        try:
            with zipfile.ZipFile(jar) as z:
                for name in z.namelist():
                    parts = name.split("/")
                    if len(parts) == 4 and parts[0] == "assets" and parts[2] == "lang" and parts[3] == "en_us.json":
                        found.add(parts[1])
        except zipfile.BadZipFile:
            print(f"skip broken jar {jar.name}")
    return found


def main():
    if not SOURCE.is_dir():
        sys.exit(f"TRANSLATIONS_FAIL missing source {SOURCE}")
    namespaces = mod_namespaces()
    kept, dropped = {}, []
    for ns in sorted(os.listdir(SOURCE)):
        lang = SOURCE / ns / "lang" / "ru_ru.json"
        if not lang.is_file():
            continue
        if ns not in namespaces:
            dropped.append(ns)
            continue
        raw = lang.read_bytes()
        json.loads(raw)
        kept[f"assets/{ns}/lang/ru_ru.json"] = raw
    if not kept:
        sys.exit("TRANSLATIONS_FAIL nothing to pack")
    meta = json.dumps({"pack": {"pack_format": PACK_FORMAT,
                                "description": "Empirecraft: русские переводы модов 1.21.1"}},
                      ensure_ascii=False, indent=2).encode()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUT, "w") as z:
        info = zipfile.ZipInfo("pack.mcmeta", (2026, 12, 4, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, meta)
        for name, raw in sorted(kept.items()):
            info = zipfile.ZipInfo(name, (2026, 12, 4, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, raw)
    print(f"TRANSLATIONS_PACK_PASS files={len(kept)} dropped={len(dropped)} out={OUT.name}")
    if dropped:
        print("dropped namespaces: " + " ".join(dropped))


if __name__ == "__main__":
    main()
