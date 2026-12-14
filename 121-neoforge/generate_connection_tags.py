#!/usr/bin/env python3
"""Строит теги соединения оград и стен для пака 1.21.1 NeoForge.

Ванильные значения берутся из data/ самого Minecraft, модовые — сканированием
blockstates в mods/*.jar. Все модовые ссылки необязательные: один отсутствующий
блок больше не ломает весь тег. Запуск с --check сверяет записанное на диске.
Ванильный jar задаётся переменной MC_SERVER_JAR (по умолчанию — путь neoform).
"""
import json, os, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODS = ROOT / 'mods'
OUT = ROOT / 'kubejs/data/minecraft/tags/block'
EXTRA = Path(os.environ.get(
    'MC_SERVER_JAR',
    '/tmp/rev/Empirecraft/neoforge/work/nf/libraries/net/minecraft/server/'
    '1.21.1-20240808.144430/server-1.21.1-20240808.144430-extra.jar'))
SUFFIX = {'fences': ('_fence',), 'fence_gates': ('_fence_gate',), 'walls': ('_wall',),
          'wall_post_override': ('_wall',)}


def vanilla(name):
    with zipfile.ZipFile(EXTRA) as jar:
        data = json.loads(jar.read(f'data/minecraft/tags/block/{name}.json'))
    values = [v if isinstance(v, str) else v['id'] for v in data['values']]
    assert values and all(v.lstrip('#').startswith('minecraft:') for v in values), name
    return values


def modded():
    found = {'fences': [], 'fence_gates': [], 'walls': []}
    for path in sorted(MODS.glob('*.jar')):
        with zipfile.ZipFile(path) as jar:
            for entry in jar.namelist():
                parts = entry.split('/')
                if len(parts) != 4 or parts[0] != 'assets' or parts[2] != 'blockstates':
                    continue
                if not parts[3].endswith('.json') or parts[1] == 'minecraft':
                    continue
                block = parts[3][:-5]
                if block.endswith('_fence_gate'):
                    found['fence_gates'].append(f'{parts[1]}:{block}')
                elif block.endswith('_fence'):
                    found['fences'].append(f'{parts[1]}:{block}')
                elif block.endswith('_wall'):
                    found['walls'].append(f'{parts[1]}:{block}')
    for tag, ids in found.items():
        assert ids, f'в паке нет блоков для тега {tag}'
        found[tag] = sorted(set(ids))
    return found


def build():
    blocks = modded()
    for tag in SUFFIX:
        values = [{'id': v, 'required': False}
                  for v in sorted(blocks.get(tag, blocks['walls'] if tag == 'wall_post_override' else blocks[tag]))]
        payload = {'replace': True, 'values': vanilla(tag) + values}
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / f'{tag}.json').write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n')
        print(f'{tag}: {len(vanilla(tag))} ванильных + {len(values)} модовых ссылок')


def check():
    for tag in SUFFIX:
        path = OUT / f'{tag}.json'
        assert path.exists(), f'нет {path}'
        data = json.loads(path.read_text())
        assert data['replace'] is True
        assert all(isinstance(v, dict) and v['required'] is False for v in data['values'][len(vanilla(tag)):])
    print('CONNECTION_TAGS_PASS')


if __name__ == '__main__':
    check() if '--check' in sys.argv else build()
