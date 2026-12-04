#!/usr/bin/env python3
"""Проверяет, что переписанные рецепты Brewin' and Chewin' для 1.21.1 не тянут Незер
и ссылаются только на существующие в паке предметы и теги жидкостей."""
import json, re, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OVERRIDES = ROOT / 'kubejs/data/brewinandchewin/recipe'
MOD = ROOT / 'mods/BrewinAndChewin-neoforge-4.5.0+1.21.1.jar'
FORBIDDEN = re.compile(r'nether_wart|crimson_fungus|warped_fungus|shroomlight|magma_block|'
                       r'blaze_powder|wither_rose|nether_brick|netherrack|soul_sand|glowstone|'
                       r'netherite|lava|quartz')


def references(value):
    if isinstance(value, list):
        for item in value:
            yield from references(item)
    elif isinstance(value, dict):
        if isinstance(value.get('item'), str):
            yield 'item', value['item']
        if isinstance(value.get('tag'), str):
            yield 'tag', value['tag'].lstrip('#')
        for key, item in value.items():
            if key not in ('item', 'tag'):
                yield from references(item)


def inventory():
    items, tags = set(), set()
    for path in sorted((ROOT / 'mods').glob('*.jar')):
        try:
            jar = zipfile.ZipFile(path)
        except zipfile.BadZipFile:
            continue
        with jar:
            for name in jar.namelist():
                parts = name.split('/')
                if len(parts) >= 5 and parts[0] == 'assets':
                    if parts[2] == 'models' and parts[3] == 'item':
                        items.add(f"{parts[1]}:" + '/'.join(parts[4:])[:-5])
                    elif parts[2] == 'blockstates':
                        items.add(f"{parts[1]}:" + '/'.join(parts[3:])[:-5])
                elif len(parts) >= 5 and parts[0] == 'data' and parts[2] == 'tags':
                    tags.add(f"{parts[1]}:" + '/'.join(parts[4:])[:-5])
    return items, tags


def main():
    items, tags = inventory()
    problems, checked = [], 0
    with zipfile.ZipFile(MOD) as jar:
        for path in sorted(OVERRIDES.rglob('*.json')):
            relative = path.relative_to(OVERRIDES).as_posix()
            original = f'data/brewinandchewin/recipe/{relative}'
            assert original in jar.namelist(), f'в моде нет исходного рецепта {original}'
            text = path.read_text(encoding='utf-8')
            if FORBIDDEN.search(text):
                problems.append(f'{relative}: остались незерские ингредиенты')
            for kind, identity in references(json.loads(text)):
                checked += 1
                if identity.startswith('minecraft:'):
                    continue
                if identity not in (tags if kind == 'tag' else items):
                    problems.append(f'{relative}: нет {kind} {identity}')
    for line in problems:
        print(line)
    print(('DRINKS_RECIPES_FAIL' if problems else 'DRINKS_RECIPES_PASS')
          + f' files={len(list(OVERRIDES.rglob("*.json")))} references={checked}')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
