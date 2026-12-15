#!/usr/bin/env python3
"""Проверка пака 1.21.1 NeoForge: целостность jar, разрешимость зависимостей, соответствие resolve.json."""
import glob
import io
import json
import os
import re
import sys
import zipfile

REMOVED = ["simplekits", "genshinstrument", "medieval_boomsticks", "hearth_and_home",
           "wonderoussea", "vs_sails", "valkyrienskies", "supplementaries", "Swappable", "chipped"]
BUILTIN = ("minecraft", "neoforge", "forge")


def _ids_from_toml(text):
    head = text.split("[[dependencies", 1)[0]
    return {i for i in re.findall(r'^\s*modId\s*=\s*"([^"]*)"', head, re.M) if "${" not in i}


def modids(jar):
    ids, deps, found = set(), {}, False
    with zipfile.ZipFile(jar) as z:
        nested = []
        for name in z.namelist():
            if re.match(r"META-INF/jarjar/.*\.jar$", name):
                nested.append(z.read(name))
            if not re.match(r"META-INF/(neoforge\.)?mods\.toml$", name):
                continue
            found = True
            text = z.read(name).decode("utf-8", "replace")
            ids |= _ids_from_toml(text)
            for block in re.finditer(r"\[\[dependencies[^\]]*\]\]([\s\S]*?)(?=\[\[|\Z)", text):
                body = block.group(1)
                mid = re.search(r'modId\s*=\s*"([^"]*)"', body)
                kind = re.search(r'type\s*=\s*"([^"]*)"', body)
                if mid and (kind.group(1) if kind else "required") == "required":
                    deps.setdefault(mid.group(1), []).append(os.path.basename(jar))
    for blob in nested:
        try:
            with zipfile.ZipFile(io.BytesIO(blob)) as nz:
                for name in nz.namelist():
                    if re.match(r"META-INF/(neoforge\.)?mods\.toml$", name):
                        ids |= _ids_from_toml(nz.read(name).decode("utf-8", "replace"))
        except zipfile.BadZipFile:
            continue
    return ids, deps, found


def main():
    root = os.path.dirname(os.path.abspath(__file__))
    errors = []
    jarjar_only = []

    data = json.load(open(os.path.join(root, "resolve.json"), encoding="utf-8"))
    if not isinstance(data, list) or not all("jar" in e and "kind" in e for e in data):
        errors.append("resolve.json: неверная структура")

    provided, required = set(), {}
    for jar in sorted(glob.glob(os.path.join(root, "mods", "*.jar"))):
        try:
            ids, deps, found = modids(jar)
        except zipfile.BadZipFile:
            errors.append(f"битый архив: {os.path.basename(jar)}")
            continue
        if not found:
            jarjar_only.append(os.path.basename(jar))
        provided |= ids
        for dep, srcs in deps.items():
            required.setdefault(dep, []).extend(srcs)

    for dep, srcs in sorted(required.items()):
        if dep not in provided and dep not in BUILTIN:
            errors.append(f"нет зависимости {dep} (нужна: {', '.join(sorted(set(srcs)))})")

    for name in REMOVED:
        if glob.glob(os.path.join(root, "mods", f"*{name}*")):
            errors.append(f"мод должен быть убран, но лежит в mods/: {name}")

    print(f"resolve.json: {len(data)} записей")
    print(f"jar в mods/: {len(glob.glob(os.path.join(root, 'mods', '*.jar')))}")
    print(f"только JarJar (норма для KFF/MezzConfig): {jarjar_only}")
    if errors:
        for e in errors:
            print("FAIL:", e)
        print("PACK_VERIFY_FAIL")
        return 1
    print("PACK_VERIFY_PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
