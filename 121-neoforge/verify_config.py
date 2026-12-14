#!/usr/bin/env python3
"""Check that every config key in config/ is still read by the matching 1.21.1 mod jar."""
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODS = ROOT / "mods"
CONFIG = ROOT / "config"

# config path -> substring of the mod jar that owns it
OWNERS = {
    "aeronauticswinds-client.toml": "create_atmospherics",
    "aeronauticswinds-common.toml": "create_atmospherics",
    "farmersrespite-common.toml": "farmersrespite",
    "handson_delight.properties": "handson_delight",
    "legendarysurvivaloverhaul-common.toml": "legendarysurvivaloverhaul",
    "rusticdelight-common.toml": "rusticdelight",
    "tfc_real_world": "tfc-real-world",
    "tfc-client.toml": "terrafirmacraft-neoforge",
    "tfc": "terrafirmacraft-neoforge",
}


def keys(path):
    found = []
    for line in path.read_text(errors="replace").splitlines():
        line = line.strip()
        if not line or line[0] in "#[" or "=" not in line:
            continue
        found.append(line.split("=", 1)[0].strip().strip('"'))
    return found


def owner(path):
    rel = path.relative_to(CONFIG).as_posix()
    for prefix, jar_part in OWNERS.items():
        if rel == prefix or rel.startswith(prefix + "/"):
            return jar_part
    return None


def jar_blob(jar_part):
    hits = [p for p in MODS.glob("*.jar") if jar_part in p.name.lower()]
    if len(hits) != 1:
        return None, f"jar for '{jar_part}': {len(hits)} matches"
    blob = b""
    with zipfile.ZipFile(hits[0]) as z:
        for name in z.namelist():
            if name.endswith(".class"):
                blob += z.read(name)
    return blob, hits[0].name


def main():
    failures = []
    checked = 0
    cache = {}
    for path in sorted(CONFIG.rglob("*")):
        if not path.is_file() or path.suffix not in (".toml", ".properties"):
            continue
        jar_part = owner(path)
        if jar_part is None:
            failures.append(f"{path.relative_to(CONFIG)}: no owner mapping")
            continue
        if jar_part not in cache:
            cache[jar_part] = jar_blob(jar_part)
        blob, name = cache[jar_part]
        if blob is None:
            failures.append(f"{path.relative_to(CONFIG)}: {name}")
            continue
        # mods build config keys from enum ids, so match case-insensitively
        lowered = blob.lower()
        missing = [k for k in keys(path) if k.encode().lower() not in lowered]
        checked += 1
        if missing:
            failures.append(f"{path.relative_to(CONFIG)} -> {name}: нет ключей {missing}")
    if failures:
        for line in failures:
            print("FAIL " + line)
        sys.exit(1)
    print(f"CONFIG_KEYS_PASS files={checked}")
    sys.exit(0)


if __name__ == "__main__":
    main()
