#!/usr/bin/env python3
"""Проверяет, что каждый предмет и тег из kubejs/server_scripts существует в паке.

Предметы ищутся в mods/*.jar (assets/<ns>/models/item|blockstates) и в данных самого
Minecraft; теги — в data/<ns>/tags/item/. Отсутствующая ссылка в KubeJS ломает рецепт
целиком, поэтому проверка обязательная.
"""
import json, re, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCRIPTS = ROOT / 'kubejs/server_scripts'
VANILLA = Path('/tmp/rev/Empirecraft/neoforge/work/nf/libraries/net/minecraft/server/'
               '1.21.1-20240808.144430/server-1.21.1-20240808.144430-extra.jar')
# Ключ компонента и id книги не являются предметами.
IGNORE = {'patchouli:book', 'empirecraft_guidebook:handbook'}
PATTERN = re.compile(r"\b(item|tag):\s*'([^']+)'")
BARE = re.compile(r"'([a-z0-9_.-]+:[a-z0-9_./-]+)'")


def inventory():
    items, tags = set(), set()
    jars = [VANILLA, *sorted((ROOT / 'mods').glob('*.jar'))]
    for path in jars:
        with zipfile.ZipFile(path) as jar:
            for name in jar.namelist():
                parts = name.split('/')
                if len(parts) >= 5 and parts[0] == 'assets':
                    if parts[2] == 'models' and parts[3] == 'item':
                        items.add(f"{parts[1]}:" + '/'.join(parts[4:])[:-5])
                    elif parts[2] == 'blockstates':
                        items.add(f"{parts[1]}:" + '/'.join(parts[3:])[:-5])
                elif len(parts) >= 5 and parts[0] == 'data' and parts[2] == 'tags' and parts[3] == 'item':
                    tags.add(f"{parts[1]}:" + '/'.join(parts[4:])[:-5])
    return items, tags


def main():
    items, tags = inventory()
    problems, seen, vanilla = [], 0, 0
    for script in sorted(SCRIPTS.glob('*.js')):
        text = script.read_text(encoding='utf-8')
        pairs = PATTERN.findall(text) + [('item', bare) for bare in BARE.findall(text)
                                         if not bare.startswith(('create:crafting/', 'minecraft:crafting_'))]
        for kind, identity in pairs:
            seen += 1
            if identity in IGNORE:
                continue
            if identity.startswith('minecraft:'):
                vanilla += 1
                continue
            pool = tags if kind == 'tag' else items
            if identity not in pool:
                problems.append(f'{script.name}: нет {kind} {identity}')
    for problem in problems:
        print(problem)
    print(('KUBEJS_REFERENCE_FAIL' if problems else 'KUBEJS_REFERENCE_PASS')
          + f' references={seen} vanilla_skipped={vanilla}')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
