#!/usr/bin/env python3
"""Check the 1.21.1 world-rules jar: mixins wired, data files valid, no Forge leftovers."""
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
JAR = ROOT / "mods" / "empirecraft-world-rules-1.0.0.jar"
MIXIN_CONFIG = "empirecraft_world_rules.mixins.json"
RECIPES = [
    "data/minecraft/recipe/enchanting_table.json",
    "data/minecraft/recipe/brewing_stand.json",
]
LANG = "assets/empirecraft_world_rules/lang/uk_ua.json"


def main():
    problems = []
    if not JAR.is_file():
        sys.exit(f"WORLD_RULES_FAIL missing {JAR.name}")
    with zipfile.ZipFile(JAR) as z:
        names = z.namelist()
        if "META-INF/neoforge.mods.toml" not in names:
            problems.append("нет META-INF/neoforge.mods.toml")
        toml = z.read("META-INF/neoforge.mods.toml").decode()
        if MIXIN_CONFIG not in toml:
            problems.append("mods.toml не подключает " + MIXIN_CONFIG)
        if MIXIN_CONFIG not in names:
            problems.append("нет " + MIXIN_CONFIG)
        else:
            config = json.loads(z.read(MIXIN_CONFIG))
            for mixin in config.get("mixins", []):
                path = "ua/empirecraft/worldrules/mixin/" + mixin + ".class"
                if path not in names:
                    problems.append(f"миксин {mixin} объявлен, но класса {path} нет")
            if not config.get("mixins"):
                problems.append("в миксин-конфиге пустой список")
        for recipe in RECIPES:
            if recipe not in names:
                problems.append("нет " + recipe)
                continue
            data = json.loads(z.read(recipe))
            conditions = data.get("neoforge:conditions", [])
            if not any(c.get("type") == "neoforge:false" for c in conditions):
                problems.append(recipe + ": нет условия neoforge:false")
        if LANG not in names:
            problems.append("нет " + LANG)
        elif "message.empirecraft_world_rules.closed" not in json.loads(z.read(LANG)):
            problems.append(LANG + ": нет ключа сообщения")
        if "empirecraft-retired-trades.json" not in names:
            problems.append("нет списка выведенных из оборота предметов")
        leftovers = [n for n in names if n.endswith((".json", ".toml"))
                     and b'"type": "forge:' in z.read(n)]
        for name in leftovers:
            problems.append(name + ": остались условия forge:")
    if problems:
        for line in problems:
            print("FAIL " + line)
        sys.exit(1)
    print("WORLD_RULES_PASS")
    sys.exit(0)


if __name__ == "__main__":
    main()
