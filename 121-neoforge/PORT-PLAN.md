# Empirecraft → 1.21.1 NeoForge: инвентаризация пака

Собрано автоматически 2026-12-04. Источники: Modrinth API (`game_versions=1.21.1`,
`loaders=neoforge`) и CurseForge через `api.cfwidget.com` — там засчитывались только файлы
с тегами `1.21.1` + `NeoForge`, без подстановки более старых версий.

## Что лежит в этой папке

```
121-neoforge/
  mods/                110 jar — точные совпадения (Modrinth + CurseForge), с зависимостями
  mods-alternatives/   11 jar — замены для модов без официальной сборки
  resolve.json         сырые данные сверки по каждому моду пака
  download.log         что и откуда скачано
  alternatives.log     какие замены подобраны и почему
  PORT-PLAN.md         этот файл
```

## Сводка

| категория | модов |
|---|---|
| Всего записей в паке 1.20.1 | 164 |
| Наши собственные моды | 37 |
| Сборка под 1.21.1 NeoForge подтверждена | 83 (74 Modrinth + 9 присланных вручную) |
| Есть только на CurseForge / через замену | 28 |
| Нет сборки вообще | 5 |
| Убираем / отказываемся | 9 |
| Заменено другим модом | 1 (`admanticheat` → `client_audit`) |

## Убираем из сборки

| мод | почему |
|---|---|
| `valkyrienskies` | Valkyrien Skies не имеет сборки под 1.21.1 — максимум 1.20.1; заменяется Sable |
| `vs_sails` | построен на API Valkyrien Skies, переписывается на Sable/Aeronautics; от мода отказываемся |
| `supplementaries` | по решению владельца пака |
| `simplekits` | по решению владельца пака — не нужен |
| `genshinstrument` | по решению владельца пака |
| `medieval_boomsticks` | по решению владельца пака — отказываемся |
| `hearth_and_home` | сборки под 1.21.1 нет — отказываемся |
| `wonderoussea` | сборки под 1.21.1 нет — исключаем |
| `Swappable Helms` | сборка 1.21.1 NeoForge от @kameker_ не требует Swappable Helms |

`admanticheat` не выкидываем «в пустоту»: его место занимает `client_audit` 2.1.5
(X-SHIELD, client audit, All-Rights-Reserved) — он уже лежит в `mods/`.

## Присланные jar — добавлено в `mods/`

Все девять проверены по `META-INF/neoforge.mods.toml`: версия, modid, лицензия, зависимости.
Уже разложены в `mods/`.

| файл | modid | версия | лицензия | зависимости (докачано) |
|---|---|---|---|---|
| `Contact-neoforge-1.21.1-1.2.3.jar` | `contact` | 1.2.3 | BSD-3 | `oelib` ≥ 0.0.7-beta — уже есть 0.3.2 |
| `hamzabus_ottoman_mod-1.0.5-neoforge-1.21.1.jar` | `hamzabus_ottoman_mod` | 1.0.5 | MIT | — |
| `letsdo-API-forge-1.3.0-beta-release-forge.jar` | `doapi` (+ `terraform`) | 1.3.0-beta | LGPL-3.0 | `architectury` — есть 13.0.12 |
| `letsdo-vinery-neoforge-1.5.6.jar` | `vinery` | 1.5.6 | Custom | `doapi` + `architectury` |
| `letsdo-foundation-neoforge-1.1.0.jar` | `foundation` | 1.1.0 | — | докачано с Modrinth |
| `fancytabsections-6.2.1-NEOFORGE-1.21.1.jar` | `fancytabsections` | 6.2.1 | MIT | — |
| `timber_joinery-1.2.0-neoforge-1.21.1.jar` | `timber_joinery` | 1.2.0 | MIT | `jei` (optional) — есть |
| `tfc_muskets-1.21.1-neoforge-1.0.3.jar` | `tfc_muskets` | 1.0.3 | Not specified | `tfc_items`, `musketmod` |
| `TFC-items-1.21.1-neoforge-1.2.1.jar` | `tfc_items` | 1.2.1 | MIT | докачано с Modrinth |
| `musketmod-1.21.1-neoforge-1.5.4.jar` | `musketmod` | 1.5.4 | — | докачано с Modrinth |
| `dawnoftimebuilder-neoforge-1.21.1-1.6.8.jar` | `dawnoftimebuilder` | 1.6.8 | MIT | `fusion` (optional) — докачано 1.3.16 |
| `client_audit-2.1.5.jar` | `clientaudit` | 2.1.5 | All-Rights-Reserved | замена ADM, конфиг X-SHIELD |

`tfc_muskets` ставим с оговоркой: его предметы используются в крафтах мушкетов из
**Epic Knights: Thirty Years War** и **Siegeworks**, для которых он изначально не
предназначался. Рецепты этих двух модов надо будет перепроверить после переноса.

Забрала: `epicknights_open_helms-1.0.0-neoforge.jar` — сборка 1.21.1 от @kameker_,
Swappable Helms ей не нужен. `medieval_boomsticks` и `hearth_and_home` отказываемся,
`wonderoussea` исключаем. `DragNs_Livestock_Overhaul` — автор заявил, что порт уже в работе,
ждём апстрим.

## Наши моды: что переписывать

Отсортировано по объёму. `VS` — файлов, завязанных на Valkyrien Skies,
`Forge` — файлов с `net.minecraftforge`, `Create` — файлов с API Create.

| мод | java | строк | VS | Forge | Create |
|---|---|---|---|---|---|
| `feudal` | 126 | 18661 | 0 | 1 | 0 |
| `towny-recruits` | 116 | 7498 | 1 | 21 | 0 |
| `sails` | 95 | 7425 | 52 | 27 | 0 |
| `forge-migration` | 36 | 6639 | 0 | 9 | 0 |
| `fauna` | 27 | 4493 | 0 | 7 | 0 |
| `tfc-integration` | 41 | 2980 | 1 | 21 | 3 |
| `kitchen-fixes` | 15 | 2874 | 0 | 4 | 0 |
| `seasonal-leaves` | 31 | 1992 | 0 | 18 | 0 |
| `engagement` | 41 | 1607 | 20 | 11 | 0 |
| `armory` | 33 | 1485 | 0 | 21 | 0 |
| `layered-armor` | 31 | 1423 | 0 | 11 | 0 |
| `forging-balance` | 31 | 1388 | 0 | 10 | 0 |
| `gameplay-interactions` | 28 | 1351 | 0 | 10 | 0 |
| `empirecraft-stamina` | 14 | 1347 | 0 | 8 | 0 |
| `seasonal-calendar` | 27 | 1342 | 0 | 5 | 0 |
| `create-posters` | 43 | 1277 | 0 | 6 | 4 |
| `world-rules` | 34 | 1204 | 0 | 7 | 0 |
| `earth-geography` | 19 | 1063 | 0 | 6 | 0 |
| `ship-cannons` | 28 | 947 | 15 | 5 | 0 |
| `ship-physics` | 7 | 865 | 6 | 4 | 0 |
| `native-content` | 7 | 743 | 0 | 4 | 0 |
| `claim-guard` | 27 | 670 | 0 | 2 | 0 |
| `siegeworks` | 26 | 651 | 10 | 8 | 0 |
| `casting` | 23 | 621 | 0 | 21 | 0 |
| `pack-fixes` | 24 | 581 | 4 | 8 | 2 |
| `chat-channels` | 11 | 578 | 0 | 1 | 0 |
| `launcher/native` | 13 | 573 | 0 | 3 | 0 |
| `steel-lockpicking` | 11 | 466 | 0 | 7 | 0 |
| `horse-genetics` | 5 | 456 | 0 | 2 | 0 |
| `locks-compat` | 10 | 440 | 0 | 7 | 0 |
| `trmt-compat` | 8 | 417 | 1 | 7 | 0 |
| `chinese-weapons` | 12 | 416 | 0 | 7 | 0 |
| `titles` | 3 | 352 | 0 | 0 | 0 |
| `survival-overhaul` | 4 | 336 | 0 | 5 | 0 |
| `medieval-create` | 5 | 330 | 0 | 1 | 3 |
| `accurate-hitboxes` | 8 | 323 | 0 | 3 | 0 |
| `workshop-balance` | 8 | 309 | 0 | 6 | 0 |
| `knockedback` | 8 | 301 | 0 | 8 | 0 |
| `ore-retrogen` | 2 | 281 | 0 | 2 | 0 |
| `alexs-wildlife` | 5 | 275 | 0 | 5 | 0 |
| `siegeworks/vs-compat` | 13 | 274 | 10 | 3 | 0 |
| `flora-integration` | 3 | 263 | 0 | 2 | 0 |
| `end-removal` | 7 | 254 | 0 | 5 | 0 |
| `overgeared-trim` | 4 | 242 | 0 | 3 | 0 |
| `content-policy` | 9 | 239 | 0 | 2 | 0 |
| `nirvana-cut` | 2 | 199 | 0 | 1 | 0 |
| `strategy-map` | 3 | 193 | 0 | 2 | 0 |
| `drinks-balance` | 4 | 192 | 0 | 2 | 0 |
| `spawn-native` | 3 | 177 | 0 | 3 | 0 |
| `immersive-crafts` | 3 | 169 | 0 | 2 | 0 |
| `provenance` | 2 | 168 | 0 | 2 | 0 |
| `death-screen` | 3 | 161 | 0 | 0 | 0 |
| `content-trim` | 2 | 156 | 0 | 2 | 0 |
| `recipe-whales` | 3 | 125 | 0 | 2 | 3 |
| `town-menu-art` | 3 | 102 | 0 | 2 | 0 |
| `immersive-smithing` | 1 | 97 | 0 | 1 | 0 |
| `tea-integration` | 2 | 91 | 0 | 1 | 0 |
| `civic-events` | 2 | 66 | 0 | 2 | 0 |
| `oelib-fix` | 2 | 59 | 0 | 0 | 0 |
| `ship-physics/water-fix` | 3 | 54 | 2 | 2 | 0 |
| `ottoman` | 3 | 42 | 0 | 3 | 0 |

Плюс 13 мелких мода-заглушки (менее 40 строк): `block-mass`, `ecology-balance`, `fleet-menu`, `handbook`, `medieval-atlas`, `menu-update`, `multiverse-compat`, `seasonal-world`, `ship-map`, `starcatcher-upgrade`, `tfc-muskets`, `tfc-network-fix`, `translations`

### Наши форки сторонних модов

Это не сторонние моды, а наши перепилы — их тоже переносим и собираем сами:

| наш мод | из чего | что вырезано / изменено |
|---|---|---|
| `create-posters` (jar `create-drafting-posters-1.20.1-1.4.0.jar`) | Create: Drafting Posters | наш форк в списке переписывания |
| `steel-lockpicking` + `locks-compat` (jar `locks-steel-only-1.20.1-1.2.4-empirecraft.1.jar`) | Locks | оставлены только стальные замки, остальные вырезаны |
| `tfc-muskets` (заглушка, 0 строк) | TFC Muskets | наши правки рецептов/предметов |

`tfc_muskets` из апстрима (см. выше) нужен как зависимость для крафтов мушкетов
в Thirty Years War и Siegeworks, поэтому он стоит в `mods/` рядом с нашими заглушками.

### Конфиги и рецепты — обязательный перенос

Переносится не только код, но и данные. Это отдельный чек-лист, без него пак
соберётся, но будет играться не так:

- **Конфиги всех модов** из `config/` 1.20.1: часть ключей в 1.21.1 переименована,
  часть новых — после переноса пройтись по каждому моду и сверить с дефолтным
  конфигом 1.21.1.
- **Вырезанный контент** (адские предметы и их участие в рецептах): все наши
  `kubejs/server_scripts`/датапак-рецепты, где удалены предметы и заменены
  ингредиенты, переносятся вручную — ID предметов в 1.21.1 местами другие.
- **Рецепты TFC Muskets**: после установки проверить, что предметы `tfc_muskets`
  действительно идут в крафты Thirty Years War и Siegeworks.
- **KubeJS-скрипты** (`kubejs/`) переносятся как есть, затем прогоняются на
  отсутствующие ID — в 1.21.1 изменились теги и некоторые имена предметов.

### Корабельный стек — переписывание с нуля

Эти моды завязаны на Valkyrien Skies и после перехода не компилируются:

| мод | строк | файлов с VS | миксинов в VS-классы |
|---|---|---|---|
| `sails` | 7425 | 52 | — |
| `engagement` | 1607 | 20 | — |
| `ship-cannons` | 947 | 15 | — |
| `siegeworks` | 651 | 10 | — |
| `siegeworks/vs-compat` | 274 | 10 | — |
| `ship-physics` | 865 | 6 | — |
| `pack-fixes` | 581 | 4 | — |
| `ship-map` | 0 | 2 | — |
| `ship-physics/water-fix` | 54 | 2 | — |
| `tfc-integration` | 2980 | 1 | — |
| `towny-recruits` | 7498 | 1 | — |
| `trmt-compat` | 417 | 1 | — |

Итого ~23299 строк, которые надо переносить на `dev.ryanhcode.sable.api.*`.

## Есть на Modrinth — уже скачано

| мод в паке | версия 1.21.1 | файл |
|---|---|---|
| `AI-Improvements-1.20-0.5.2.jar` | 0.5.3 | `AI-Improvements-1.21-0.5.3.jar` |
| `alternate_current-mc1.20-1.7.0.jar` | neoforge-mc1.21-1.9.0 | `alternate_current-mc1.21-1.9.0.jar` |
| `amendments-1.20-2.2.6.jar` | 1.21-2.3.4 | `amendments-1.21-2.3.4-neoforge.jar` |
| `AnvilRepairing-Forge-1.20.1-4.0.10.jar` | 21.1.1 | `anvilrepairing-neoforge-1.21.1-21.1.1.jar` |
| `architectury-9.2.14-forge.jar` | 13.0.12+neoforge | `architectury-13.0.12-neoforge.jar` |
| `athena-forge-1.20.1-3.1.2.jar` | 4.0.6 | `athena-neoforge-1.21.1-4.0.6.jar` |
| `axiomata-forge-0.1.0-beta.10-1.20.1.jar` | 0.1.0-beta.10+neoforge.1.21.1 | `axiomata-neoforge-0.1.0-beta.10+1.21.1.jar` |
| `betsyross-2.1.2+mc.1.20.1-forge.jar` | 3.1.1+mc.1.21.1-neoforge | `betsyross-3.1.1+mc.1.21.1-neoforge.jar` |
| `bettercombat-forge-1.9.0+1.20.1.jar` | 2.4.0+1.21.1-neoforge | `bettercombat-neoforge-2.4.0+1.21.1.jar` |
| `BrewinAndChewin-1.20.1-3.2.1-empirecraft-drinks.1.jar` | 4.5.0+1.21.1-neoforge | `BrewinAndChewin-neoforge-4.5.0+1.21.1.jar` |
| `callablehorses-1.20.1-1.3.0.1.jar` | 2.0.0 | `callablehorses-neoforge-1.21.1-2.0.0.jar` |
| `chatplus-forge-2.8.1-empirecraft.3.jar` | 2.10.0 | `chatplus-neoforge-2.10.0.jar` |
| `chipped-forge-1.20.1-3.0.7-empirecraft.3.jar` | 4.0.2 | `chipped-neoforge-1.21.1-4.0.2.jar` |
| `citadel-2.6.3-1.20.1.jar` | 2.7.1 | `citadel-2.7.1-1.21.1.jar` |
| `cloth-config-11.1.136-forge.jar` | 15.0.140+neoforge | `cloth-config-15.0.140-neoforge.jar` |
| `Clumps-forge-1.20.1-12.0.0.4.jar` | 19.0.0.1 | `Clumps-neoforge-1.21.1-19.0.0.1.jar` |
| `copycats-3.0.10+mc.1.20.1-forge-empirecraft-recipes.1.jar` | 3.0.11+mc.1.21.1-neoforge | `copycats-3.0.11+mc.1.21.1-neoforge.jar` |
| `coroutil-forge-1.20.1-1.3.7.jar` | 1.21.0-1.3.8 | `coroutil-neoforge-1.21.0-1.3.8.jar` |
| `corpse-forge-1.20.1-1.0.23.jar` | neoforge-1.21.1-1.1.22 | `corpse-neoforge-1.21.1-1.1.22.jar` |
| `create-1.20.1-6.0.8-medieval.4.jar` | 6.0.10+mc1.21.1 | `create-1.21.1-6.0.10.jar` |
| `createbigcannons-5.11.4-mc.1.20.1-forge-medieval.2.jar` | 5.11.7 | `createbigcannons-5.11.7+mc.1.21.1.jar` |
| `curios-forge-5.14.1+1.20.1.jar` | 9.6.1+1.21.1 | `curios-neoforge-9.6.1+1.21.1.jar` |
| `dynamic-fps-3.11.4+minecraft-1.20.0-forge.jar` | 3.11.4 | `dynamic-fps-3.11.4+minecraft-1.21.0-neoforge.jar` |
| `ecologics-forge-1.20.1-2.2.7.jar` | 2.3.12-NeoForge | `Ecologics-NeoForge-1.21.1-2.3.12.jar` |
| `embeddium-0.3.31+mc1.20.1.jar` | 1.0.15+mc1.21.1 | `embeddium-1.0.15+mc1.21.1.jar` |
| `emotecraft-for-MC1.20.1-2.2.7-b.build.50-forge.jar` | 2.4.12+1.21.1-forge | `emotecraft-for-MC1.21.1-2.4.12-neoforge.jar` |
| `entityculling-forge-1.11.3-mc1.20.1.jar` | 1.12.2 | `entityculling-neoforge-1.12.2-mc1.21.1.jar` |
| `epic-knights-all-in-one-1_20_1-forge-empirecraft.1.jar` | 10.17 | `epic-knights-1.21.1-neoforge-10.17.jar` |
| `epicdeathscreen-forge-1.20.1-1.1.0-beta.2-empirecraft.1.jar` | 2.0 | `epicdeathscreen-neoforge-1.21.1-1.1.0-beta.2.jar` |
| `etched-3.0.4.jar` | 5.1.0 | `etched-5.1.0.jar` |
| `FarmersDelight-1.20.1-1.3.4-empirecraft.1.jar` | 1.21.1-1.3.4 | `FarmersDelight-1.21.1-1.3.4.jar` |
| `ferritecore-6.0.1-forge.jar` | 7.0.3-neoforge | `ferritecore-7.0.3-neoforge.jar` |
| `fruitsdelight-1.1.3-empirecraft-recipes.1.jar` | 1.2.14+2 | `fruitsdelight-1.2.14+2.jar` |
| `gardentrails-forge-1.20.1-0.1.14-empirecraft.1.jar` | 0.2.4 | `gardentrails-neoforge-1.21.1-0.2.4.jar` |
| `geckolib-forge-1.20.1-4.8.4.jar` | 4.9.6 | `geckolib-neoforge-1.21.1-4.9.6.jar` |
| `GlitchCore-forge-1.20.1-0.0.1.1 (1).jar` | — | не в паке: нужен был только SereneSeasons |
| `handcrafted-forge-1.20.1-3.0.6.jar` | 4.0.3 | `handcrafted-neoforge-1.21.1-4.0.3.jar` |
| `ImmediatelyFast-Forge-1.5.5+1.20.4.jar` | 1.6.15+1.21.1-neoforge | `ImmediatelyFast-NeoForge-1.6.15+1.21.1.jar` |
| `immersive_melodies-0.8.0+1.20.1-forge.jar` | 0.8.5+1.21.1 | `immersive_melodies-neoforge-0.8.5+1.21.1.jar` |
| `immersive_paintings-0.6.13+1.20.1-forge.jar` | 0.8.1+1.21.1 | `immersive_paintings-neoforge-1.21.1-0.8.1.jar` |
| `Jade-1.20.1-Forge-11.13.3.jar` | 15.10.6+neoforge | `Jade-1.21.1-NeoForge-15.10.6.jar` |
| `jei-1.20.1-forge-15.56.0.205.jar` | 19.76.1.484 | `jei-1.21.1-neoforge-19.76.1.484.jar` |
| `journeymap-forge-1.20.1-6.0.7.jar` | 1.21.1-6.0.10+neoforge | `journeymap-neoforge-1.21.1-6.0.10.jar` |
| `konkrete_forge_1.8.0_MC_1.20-1.20.1.jar` | 1.9.9-1.21-neoforge | `konkrete_neoforge_1.9.9_MC_1.21.jar` |
| `kotlinforforge-4.12.0-all (1).jar` | 5.13.0 | `kotlinforforge-5.13.0-all.jar` |
| `kubejs-forge-2001.6.5-build.26.jar` | 2101.7.2-build.381 | `kubejs-neoforge-2101.7.2-build.381.jar` |
| `legendarysurvivaloverhaul-1.20.1-2.4.7-empirecraft.3.jar` | 1.21.1-2.4.7.2 | `legendarysurvivaloverhaul-1.21.1-2.4.7.2.jar` |
| `modernfix-forge-5.27.89+mc1.20.1.jar` | 5.28.0+mc1.21.1 | `modernfix-neoforge-5.28.0+mc1.21.1.jar` |
| `moonlight-1.20-2.16.37-forge.jar` | 1.21.1-3.9.2 | `moonlight-1.21.1-3.9.2-neoforge.jar` |
| `naturalist-5.0pre5+forge-1.20.1.jar` | 2.0.7+1.21.1-neoforge | `naturalist-2.0.7-neoforge-1.21.1.jar` |
| `nirvana-forge-1.2.5 (1).jar` | Fabric-1.21.1-21.0 | `NirvanaBV Fabric-1.21.1-21.0.mrpack` |
| `noisium-forge-2.3.0+mc1.20-1.20.1.jar` | 2.3.0+mc1.21-1.21.1 | `noisium-neoforge-2.3.0+mc1.21-1.21.1.jar` |
| `ok_zoomer-forge-5.4.0-beta.9.jar` | 10.0.0-beta.13+neo | `ok_zoomer-neo-10.0.0-beta.13.jar` |
| `packetfixer-3.3.2-1.18-1.20.4-merged.jar` | 3.3.1 | `packetfixer-3.3.1-1.20.5-1.21.X-merged.jar` |
| `Patchouli-1.20.1-85-FORGE.jar` | 1.21.1-93-neoforge | `Patchouli-1.21.1-93-NEOFORGE.jar` |
| `Placebo-1.20.1-8.6.3.jar` | 1.21.1-9.9.4 | `Placebo-1.21.1-9.9.4.jar` |
| `player-animation-lib-forge-1.0.2-rc1+1.20.jar` | 2.0.4+1.21.1-forge | `player-animation-lib-forge-2.0.4+1.21.1.jar` |
| `polytone-1.20-3.5.26.jar` | 1.21-5.3.8 | `polytone-1.21-5.3.8-neoforge.jar` |
| `pop_up_emotes-1.5.6.jar` | 1.5.6 | `pop_up_emotes-1.5.6.jar` |
| `resourcefulconfig-forge-1.20.1-2.1.3.jar` | 3.0.11 | `resourcefulconfig-neoforge-1.21-3.0.11.jar` |
| `resourcefullib-forge-1.20.1-2.1.29.jar` | 3.0.12 | `resourcefullib-neoforge-1.21-3.0.12.jar` |
| `rhino-forge-2001.2.3-build.10.jar` | 2101.2.8-build.91+Rhino-1.21 | `rhino-2101.2.8-build.91.jar` |
| `rusticdelight-forge-1.20.1-1.5.1.jar` | 1.7.1 | `rusticdelight-neoforge-1.21-1.7.1.jar` |
| `SereneSeasons-forge-1.20.1-9.1.0.3.jar` | — | не в паке: климат и сезоны ведёт `tfc_real_world` (см. `TFC-REAL-WORLD.uk.md`) |
| `siegeworks-forge-0.1.0-beta.11-1.20.1-empirecraft.4.jar` | 0.1.0-beta.11+neoforge.1.21.1 | `siegeworks-neoforge-0.1.0-beta.11+1.21.1.jar` |
| `sound-physics-remastered-forge-1.20.1-1.5.1.jar` | neoforge-1.21.1-1.5.2 | `sound-physics-remastered-neoforge-1.21.1-1.5.2.jar` |
| `spark-1.10.53-forge.jar` | 1.10.124-neoforge | `spark-1.10.124-neoforge.jar` |
| `starcatcher-3.3.10-FORGE-1.20.1.jar` | 4.4-NEOFORGE-1.21.1 | `starcatcher-4.4-NEOFORGE-1.21.1.jar` |
| `starcatcher_delight-3.2.1-FORGE-1.20.1.jar` | 4.4-NEOFORGE-1.21.1 | `starcatcher-4.4-NEOFORGE-1.21.1.jar` |
| `structure_layout_optimizer-forge-1.0.11.jar` | 1.0.13+1.21.1-neoforge | `structure_layout_optimizer-neoforge-1.0.13.jar` |
| `TerraFirmaCraft-Forge-1.20.1-3.2.30-empirecraft.4.jar` | 4.2.16 | `TerraFirmaCraft-NeoForge-1.21.1-4.2.16.jar` |
| `TreeChop-1.20.1-forge-0.19.0-fixed.jar` | 0.19.3 | `TreeChop-1.21.1-neoforge-0.19.3.jar` |
| `voicechat-forge-1.20.1-2.6.22.jar` | neoforge-1.21.1-2.6.27 | `voicechat-neoforge-1.21.1-2.6.27.jar` |
| `vortylib-forge-1.20.1-1.2.5.2.jar` | 1.3.1 | `vortylib-neoforge-1.3.1.jar` |
| `weaversparadise-1.6.4.1-empirecraft.5.jar` | 1.6.4 | `weaversparadise-1.6.4.jar` |

## Только CurseForge или через замену

| мод в паке | что взято | источник |
|---|---|---|
| `accuratehitboxes-neoforge-2.4.2-empirecraft.1-1.20.1.jar` | `—` | замена: `countereds-accurate-hitboxes` |
| `alexsmobs-1.22.9-empirecraft.2.jar` | `—` | замена: `alexs-mobs-1.21.1` |
| `astikorcarts-1.20.1-1.1.8 (1).jar` | `—` | замена: `astikor-carts` |
| `blockandboard-forge-1.20.1-0.6.0.jar` | `blockandboard-neoforge-1.21.1-0.6.1.jar` | CurseForge |
| `chineseweapons-forge-1.20.1-1.2.1.6-empirecraft.2.jar` | `chineseweapons-neoforge-1.21.1-1.2.2.2.jar` | CurseForge |
| `combatlog-2.8.4-forge+1.20.1.jar` | `combatlog-2.8.7-neoforge-1.21.1.jar` | CurseForge |
| `coolrain-1.20.1-Forge-1.0.3.jar` | `coolrain-1.1.0-1.21.1-neoforge.jar` | CurseForge |
| `decorative_blocks-forge-1.20.1-4.1.3.jar` | `—` | замена: `decorative-blocks-reborn` |
| `diegesis-forge-1.20.1-1.0.0-beta.11-empirecraft.1.jar` | `diegesis-neoforge-1.21.1-1.0.0-beta.21.jar` | CurseForge |
| `downedstate-1.0.0.jar` | `—` | замена: `bleedout` |
| `Dumplings Delight-1.20.1-Forge-1.3.2.jar` | `—` | замена: `dumplings-delight-rewrapped` |
| `epic-knights-thirty-years-war-1.20.1-forge-1.3-empirecraft.1.jar` | `epic-knights-thirty-years-war-1.21.1-neoforge-1.3.jar` | CurseForge |
| `epicknights_open_helms-1.3-forge-1.20.1.jar` | `epicknights_open_helms-1.0.0-neoforge.jar` | CurseForge |
| `farmersrespite-1.20.1-2.1.2-empirecraft-recipes.2.jar` | `—` | замена: `farmers-respite-unofficial-port` |
| `FastFurnace-1.20.1-8.0.2.jar` | `FastFurnace-1.21.1-9.0.1.jar` | CurseForge |
| `floraexpansion-0.5-empirecraft.2-forge-mc1.20.1.jar` | `floraexpansion-0.5-neoforge-mc1.21.1.jar` | CurseForge |
| `foxrallsvisors-1.0.6.jar` | `foxrallsvisors-1.0.6.jar` | CurseForge |
| `handson_delight-forge-1.20.1-1.5.0-empirecraft.1.jar` | `—` | замена: `handson-delight` |
| `libtooltips-2.3.2-FORGE-1.20.1.jar` | `libtooltips-3.0-NEOFORGE-1.21.1.jar` | CurseForge |
| `medieval_paintings-1.20-7.0.jar` | `medieval_paintings-1.21.1-7.0.jar` | CurseForge |
| `melody_forge_1.0.3_MC_1.20.1-1.20.4.jar` | `melody_neoforge_1.0.10_MC_1.21.jar` | CurseForge |
| `OELib-forge-1.20.1-0.2.4.1.jar` | `oelib-neoforge-1.21.1-0.3.2.jar` | CurseForge |
| `Quick Skin - Forge - 1.20.1-3.1.1.jar` | `Quick-Skin-NeoForge-1.21.1-5.0.2.jar` | CurseForge |
| `recruits-1.20.1-1.15.2-empirecraft.2.jar` | `recruits-1.21.1-1.15.2.jar` | CurseForge |
| `ritchiesprojectilelib-2.1.1+mc.1.20.1-forge.jar` | `—` | замена: `rpl` |
| `selling_bin-1.4.3-FORGE-1.20.1.jar` | `SellingBin-mc1.21.1-v1.1.1-neoforge.jar` | CurseForge |
| `spawn-4.0.8-1.20.1-empirecraft.2.jar` | `—` | замена: `spawn-mod` |
| `trmt-0.5.1b-1.20.1-forge-empirecraft.3.jar` | `—` | замена: `the-roads-more-travelled` |

## Нет сборки под 1.21.1 NeoForge

Осталось пять. Остальное из прежнего списка уже разобрано: найдено и лежит в `mods/`,
переехало в «Наши форки» или отброшено (см. выше).

| мод в паке | статус |
|---|---|
| `DragNs_Livestock_Overhaul-1.20.1-3.9.4.jar` | автор заявил, что порт на 1.21.1 уже делается — ждём апстрим |
| `immersive-smithing-1.3.1.jar` | собираем сами, GPL-3.0 (ниже) |
| `immersive_jewelry_1.3.1.jar` | собираем сами, GPL-3.0 (ниже) |
| `immersive_tanning_1.3.0.jar` | собираем сами, GPL-3.0 (ниже) |
| `memoryleakfix-forge-1.17+-1.1.5.jar` | сборки под NeoForge нет; ModernFix 5.28 в паке закрывает ту же задачу |

## Immersive-серия (tanning / jewelry / smithing) — GPL-3.0, переносим сами

Апстрим один и тот же — `otectus/Immersive{Tanning,Jewelry,Smithing}` на GitHub, лицензия
GPL-3.0. На CurseForge у всех трёх только 1.20.1, поэтому 1.21.1 надо собирать из исходников:

| мод | репозиторий | версия апстрима | что сделать |
|---|---|---|---|
| Immersive Tanning | `otectus/ImmersiveTanning` | 1.4.0, Forge 47.4.23 | порт на NeoForge 21.1 + 1.21.1 |
| Immersive Jewelry | `otectus/ImmersiveJewelry` | 1.3.0, Forge 47.4.23 | то же |
| Immersive Smithing | `otectus/ImmersiveSmithing` | 1.3.0, Forge 47.4.23 | то же |

Работы немного: это небольшие моды с простой логикой (дубление кож, огранка, ковка), но
каждый нужно пересобрать под NeoForge и прогнать по рецептам и тегам 1.21.

## Приваты и Towny — что переписывать

`towny-recruits` (116 java-файлов, 7 498 строк) целиком на `net.minecraftforge`, плюс
зависимость от Towny API. Это второй по объёму мод после `feudal` и самая тяжёлая часть
не-корабельной миграции: затронуты 21 файл с Forge-API и вся логика приватов, налогов и
рекрутов. Отдельно `claim-guard` (27 файлов, 670 строк) — более тонкий слой поверх тех же
данных, его проще переписать после `towny-recruits`.

## Пушки — состояние

Create Big Cannons и Siegeworks под 1.21.1 есть (см. таблицы выше), `supplementaries`
убираем, как договорились. `tfc_muskets` в паке, но его предметы идут в крафты
мушкетов Thirty Years War и Siegeworks — после сборки проверить рецепты. Наш
`siegeworks` (651 строка) при этом завязан на Valkyrien Skies в 10 файлах — это часть
корабельного стека, а не просто баллистика. `ship-cannons` (947 строк, 15 файлов с VS)
тоже уходит в переписывание на Sable.

## Что делать дальше

1. `mods/` — стартовая точка для сборки 1.21.1: 110 jar, включая зависимости.
2. `mods-alternatives/` — 11 замен (неофициальные порты Alex's Mobs, Decorative Blocks Reborn,
   Farmers Respite, Bleedout вместо Downed State и т.д.). Каждую надо принять или отклонить.
   `Contact` уже перенесён в `mods/` как точное совпадение.
3. Корабельный стек (`sails`, `ship-cannons`, `engagement`, `ship-physics`, `bridge`,
   `ship-map`) — переписывание на Sable, это основной объём работ.
4. Перенос `config/` и `kubejs`/датапак-рецептов (чек-лист выше) — без этого пак
   запустится, но с чужим балансом.
5. Остальные наши 60+ модов — механический перенос Forge → NeoForge плюс DataComponents.
