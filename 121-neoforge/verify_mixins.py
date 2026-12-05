#!/usr/bin/env python3
"""Check every mixin config in the pack: each listed class must exist in its jar."""
import json
import re
import sys
import zipfile
from pathlib import Path

MODS = Path(__file__).resolve().parent / "mods"


def configs_in(jar):
    """Mixin configs are declared in neoforge.mods.toml or named *.mixins.json."""
    names = [n for n in jar.namelist() if n.endswith(".mixins.json")]
    toml = next((n for n in jar.namelist() if n.endswith("neoforge.mods.toml")), None)
    if toml:
        text = jar.read(toml).decode("utf-8", "replace")
        for match in re.finditer(r'config\s*=\s*"([^"]+)"', text):
            name = match.group(1)
            if name not in names and name in jar.namelist():
                names.append(name)
    return names


def main():
    problems = []
    checked = 0
    for path in sorted(MODS.glob("*.jar")):
        try:
            jar = zipfile.ZipFile(path)
        except zipfile.BadZipFile:
            problems.append(f"{path.name}: not a zip")
            continue
        for config_name in configs_in(jar):
            data = json.loads(jar.read(config_name))
            package = data.get("package", "").replace(".", "/")
            for section in ("mixins", "client", "server"):
                for entry in data.get(section, []):
                    checked += 1
                    target = f"{package}/{entry.replace('.', '/')}.class" if package else f"{entry.replace('.', '/')}.class"
                    if target not in jar.namelist():
                        problems.append(f"{path.name}: {config_name} lists {entry}, no {target}")
    for line in problems:
        print(line)
    print(f"MIXINS_{'FAIL' if problems else 'PASS'} configs_entries={checked} problems={len(problems)}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
