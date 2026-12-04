# Статус переноса на 1.21.1 NeoForge

Обновлено 2026-12-04.

## Решения по составу пака

| мод | решение |
|---|---|
| `multiverse-compat` | выброшен: от Multiverse отказались, доп. измерений больше нет |
| `knockedback` | выброшен из пака. All Rights Reserved, только 1.20.1. **Автор (L33T0V) 04.12.2026 согласился сам сделать порт под 1.21.1 NeoForge** — ждём его сборку, свой порт не пишем |
| `downedstate` | остаётся, заменяет knockedback до появления порта автора |
| `vs_sails` | выброшен целиком |
| `valkyrienskies` | выброшен: физика переходит на Create: Aeronautics / Sable |
| `empirecraft-ship-physics` | выброшен (был на VS-API) |
| `empirecraft-ship-cannons` | выброшен; пушки — CBC + Siegeworks |
| корабельные флаги | **не выброшены**, система описана в `SHIP-FLAGS.md` и переносится на Sable отдельным модом |
| `mods-alternatives/*` | все 11 jar перенесены в `mods/` (дубль `ritchiesprojectilelib` удалён) |

После переноса не хватало трёх зависимостей — скачаны и добавлены:
`astikorcartsredux-1.2.4`, `teallib-1.3.teal`, `TFCRegistryAPI-1.21.x-1.2`.
`verify_pack.py` → `PACK_VERIFY_PASS`, 123 jar, exit 0.

## Тулчейн порта

Свой сборщик без Gradle: `neoforge/sdk.py` (ставит сервер NeoForge 21.1.268,
пишет `build/classpath.txt` — 94 jar, MC 1.21.1 с официальными именами mojmap)
и `neoforge/build.py` (javac + jar + sha256 для одного мода).

```bash
cd neoforge
python3 sdk.py
python3 build.py provenance
```

Нужен исходящий доступ к `maven.neoforged.net` (прокси берётся из `HTTPS_PROXY`).

## Что уже перенесено

| мод | строк | статус |
|---|---|---|
| `provenance` | 168 | **собран**: `neoforge/dist/empirecraft-provenance-1.1.0.jar`, PASS |
| `end-removal` | 163 | в работе: миксины на SRG-именах (`m_135782_`, `m_5776_`, `m_6087_`), их надо переписать на mojmap-имена 1.21.1, иначе класс не соберётся |

## Что выяснено по API (важно для следующих модов)

- `net.minecraftforge.*` → `net.neoforged.neoforge.*`; `net.minecraftforge.eventbus` → `net.neoforged.bus`.
- `@Mod.EventBusSubscriber` больше нет: `@EventBusSubscriber(modid = ID, bus = EventBusSubscriber.Bus.GAME)` из `net.neoforged.fml.common`.
- `ForgeRegistries.ITEMS` → `BuiltInRegistries.ITEM` (и так для BLOCK, ENTITY_TYPE).
- `ItemStack.getOrCreateTag()/getTag()` удалены: `DataComponents.CUSTOM_DATA` + `CustomData.of(tag)` / `data.copyTag()`.
- `MissingMappingsEvent` в NeoForge 21.1 отсутствует — моды, которые на нём держались (`spawn-native`, часть `end-removal`), требуют другой механики (миграция через `IdMappingEvent`/датафикс, либо отказ от миграции старых миров).
- SRG-имена вида `m_269226_` в миксинах не работают: NeoForge 21.1 использует официальные имена, миксины надо переписать на читаемые методы.

## Порядок дальнейшего переноса

1. `end-removal` (163) — переписать миксины, убрать `MissingMappingsEvent`.
2. `civic-events` (66), `overgeared-trim` (82), `town-menu-art` (102), `chinese-weapons` (133).
3. `content-trim` (55), `content-policy` (239), `survival-overhaul` (217).
4. Средние: `locks-compat` (440), `steel-lockpicking` (430), `client-debug` (544), `claim-guard` (670), `world-rules` (1204).
5. Крупные: `armory`, `casting`, `pack-fixes`, `bridge`, `towny-recruits` (7498).
6. Корабельный мод флагов — по `SHIP-FLAGS.md`, после появления Sable API.
