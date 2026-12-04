# Статус переноса на 1.21.1 NeoForge

Обновлено 2026-12-04.

## Решения по составу пака

| мод | решение |
|---|---|
| `multiverse-compat` | выброшен: от Multiverse отказались, доп. измерений больше нет |
| `ceramics-fix` | выброшен: Ceramics в паке не было и не будет |
| `knockedback` | выброшен из пака. All Rights Reserved, только 1.20.1. **Автор (L33T0V) 04.12.2026 согласился сам сделать порт под 1.21.1 NeoForge** — ждём его сборку, свой порт не пишем |
| `downedstate` | остаётся, заменяет knockedback до появления порта автора |
| `vs_sails` | выброшен целиком |
| `valkyrienskies` | выброшен: физика переходит на Create: Aeronautics / Sable |
| `empirecraft-ship-physics` | выброшен (был на VS-API) |
| `empirecraft-ship-cannons` | выброшен; пушки — CBC + Siegeworks |
| корабельные флаги | **не выброшены**, система описана в `SHIP-FLAGS.md` и переносится на Sable отдельным модом |
| `mods-alternatives/*` | все 11 jar перенесены в `mods/` (дубль `ritchiesprojectilelib` удалён) |
| `empirecraft-earth`, `seasonal-world`, `ore-retrogen` | не портируются: рельеф, климат, тектоника, реки и вулканы идут из `tfc_real_world` (см. `TFC-REAL-WORLD.uk.md`) |
| `SereneSeasons` + `GlitchCore` | выброшены из пака вместе с `config/sereneseasons` и тегами `kubejs/data/sereneseasons`: климат и сезоны теперь TFC Real World; LSO берёт температуру из TFC напрямую |
| Оптимизация | добавлены Lithium, BadOptimizations, Saturn, FastSuite, Particle Core (+Fzzy Config), Krypton Reno; Ultra Fast Pregen — как инструмент предгенерации; Async отклонён (альфа). Разбор — `OPTIMIZATION.uk.md` |
| `fauna`, `flora-integration` (региональный спавн) | перенесены в свой мод `mods/empirecraft-wildlife-1.0.0.jar`: спавн по TFC-климату карт и сезону TFC, правила в `wildlife_rules.json` |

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
| `provenance` | 168 | **собран**: `dist/empirecraft-provenance-1.1.0.jar` |
| `end-removal` | 163 | **собран**: `dist/empirecraft-no-end-1.1.0.jar`; SRG-миксин переписан на mojmap (`getItem`), `MissingMappingsEvent` выброшен, теги `tags/items` → `tags/item` |
| `content-trim` | 55 | **собран**: `dist/empirecraft-content-trim-1.1.0.jar`; осталась блокировка мобов, ремап через `MissingMappingsEvent` выброшен, `recipes` → `recipe` |
| `overgeared-trim` | 82 | **собран**: `dist/empirecraft-overgeared-trim-1.1.0.jar`; миксин на `RecipeManager.apply` (mojmap-имя вместо `m_5787_`) |
| `civic-events` | 66 | **собран**: `dist/empirecraft-civic-1.1.0.jar`; написан прямо против API Starcatcher 4.4 (`FishApi.getKey(Level, FishProperties)`, `SCDataAttachments.FISHING_BOB`), рефлексия осталась только на Bukkit-плагин |
| `town-menu-art` | 102 | **собран**: `dist/empirecraft-menu-art-1.2.0.jar`; `DeferredRegister.Items`, JEI 19 |
| `content-policy` | 239 | **собран**: `dist/empirecraft-content-policy-1.2.0.jar`; замены предметов выброшены (мир пересоздаётся), остались запрет блоков и мобов |
| `locks` (новый, один мод вместо двух) | ~330 | **собран**: `dist/empirecraft-locks-1.0.0.jar`; поверх `locks_reforged` 1.21.1 — только стальная линия и ключи, прочие замки/отмычки не попадают в креатив и не крафтятся, заблокированный сундук не отдаёт предметы воронкам, включая сундук TFC |
| `survival-overhaul` | 217 | **собран**: `dist/empirecraft-survival-1.3.0.jar`; работает поверх LSO 2.4.7.2 (1.21.1). Миксин на `Config.Baked.bakeCommon` жёстко выключает health overhaul, body damage и кастомную регенерацию, поэтому конфиг их не включит |

| `ore-retrogen` | 281 | **собран**: `dist/empirecraft-ore-retrogen-1.1.0.jar`; capabilities → `AttachmentType` на чанке, конфиг → `ModConfigSpec`, `ChunkEvent`/`ServerTickEvent.Post` вместо Forge-событий |
| `workshop-balance` | 473 | **собран**: `dist/empirecraft-workshop-1.0.0.jar`; поверх `siegeworks` beta.11: плавка требует топлива, партии живут в `SavedData` уровня и переживают рестарт, диаметр вводится в меню. `SimpleChannel` → `CustomPayload`/`PayloadRegistrar`, SRG → mojmap |
| `death-screen` | 209 | **собран**: `mods/epicdeathscreen-neoforge-1.21.1-1.1.0-beta.2-empirecraft.1.jar`. Апстрим 1.21.1 уже на mojmap и сам проигрывает кассету, поэтому ремап не нужен; ASM-оверлей добавляет поле `empirecraft$sound`, подменяет cue в `tick()` и `ClientFiles.phrase` на нашу обёртку, переносит `profiles.tsv` (61 правило), uk-локаль и звуки `empirecraft/*`. Апстрим-jar из пака убран, иначе дубль modId |
| `handbook` | 661 KB | **собран**: `mods/empirecraft-handbook-1.0.9-neoforge.jar` — справочник Patchouli: `neoforge.mods.toml`, `data/<ns>/recipe/handbook.json`, компонент `patchouli:book` вместо nbt, `pack_format` 34; текст книги не переписывался |
| `medieval-atlas` | 44 | **собран**: `client/EmpireCraft-Medieval-Atlas-1.0.0-neoforge.zip` — арт не менялся, у пакета иконок `pack_format` 15→34 для 1.21.1; тема `.theme2.json` схема 2, JourneyMap 6.0.10 её же и ждёт; все текстуры, на которые ссылается тема, проверены на наличие |
| `tea-integration` | 131 | **готово**: `kubejs/` — 29 файлов; `tags/items`→`tags/item`, `recipes`→`recipe`, `forge:*`→`c:*`; каждая ссылка на тег/предмет сверена с паком, неразрешимые отброшены (0) |
| `naval-flags` | 174 | **собран**: `mods/empirecraft-flags-1.0.0.jar` — перенос корабельных флагов с Valkyrien Skies на Sable 2.0.6 (`SubLevelContainer`, `LevelPlot.getSubLevel`), режимы и ширина по корпусу; на 1.21.1 клиентских классов нет, поэтому блок без своей модели |
| `drinks-balance` | 101 | **готово** (рецептурная часть): `kubejs/data/brewinandchewin/recipe/` — 6 файлов без Незера; варка/выдержка вина (Java-патч Vinery) не переносилась: в 1.21.1 нужен клиентский jar |
| `block-connections` | 119 | **готово**: `generate_connection_tags.py` собирает теги `fences`/`fence_gates`/`walls`/`wall_post_override` из ванильных данных и blockstates пака (2+11+25+7 ванильных, 22+14+105 модовых ссылок, все `required:false`) |
| `menu-update` | — | **переводы перенесены**: `build_translations_pack.py` собирает `client/EmpireCraft-Translations-1.0.0-neoforge.zip` — 57 namespace с `ru_ru` из `empirecraft-pack-fixes`; 34 выброшены (мода нет в паке 1.21.1 либо namespace переименован, перевод уже приходит в jar). Сам плагинный сборочный пак (`feudal`, `towny-journeymap`) — Bukkit 1.20.1, остаётся в `bridge` |
| `ecology-balance` | — | выброшен: `PolicyTest.java` — тестовый стенд политики генерации, не мод |
| `trader-fix` | 176 | выброшен: `NativeTrades` — тестовый мод («only installed in disposable native test servers»), проверяет `world-rules.TradePolicy`; в релиз не входит |
| `titles`, `fauna`, `provisions`, `startup-fixes` | — | Bukkit-плагины (Towny/Feudal), остаются в `bridge` до появления Towny на 1.21.1 |
| `config` | — | **перенесён**: в `config/` лежат `legendarysurvivaloverhaul-common.toml`, `rusticdelight-common.toml`, `tfc_real_world/common.toml`; `verify_config.py` сверяет каждый ключ с байткодом соответствующего 1.21.1-jar (6 файлов). Из `farmersrespite-common.toml` убраны `enableBoneMealTeaBush`/`enableBoneMealCoffeeBush` — в 1.21.1 их больше нет. `epicknights/general.json5` и `empirecraft-ship-physics.json` не переносились: базового Epic Knights и Valkyrien Skies в паке нет |
| `world-rules` | 1204 | **ядро собранo**: `mods/empirecraft-world-rules-1.0.0.jar` — чары (`EnchantmentMenu.clickMenuButton`) и варка (`BrewingStandBlockEntity.doBrew`/`isBrewable`) закрыты миксинами, рецепты стола/стойки дают `neoforge:false`, двери Create не ставятся (`RightClickBlock`), `/enchant` отбивается, сохранённые сделки жителей чистятся от чар/зелий (`VillagerOffersMixin` + `TradePolicy` на компонентах), `SeedMarket` — 29 позиций у странствующего торговца. Не перенесено: `NaturalRenewal` (семплирование участков через Towny), `PvpMigration`, старые `overgeared`-рецепты (мода нет в паке). Проверка — `verify_world_rules.py` |
| `flora-integration` | 263 | **собран**: `mods/empirecraft-flora-rules-1.0.0.jar` — вместо ASM-патча обычный NeoForge-мод: миксин на `FlaxBlock.randomTick` (лён не спеет вне 5…27 °C или при влажности < 20 на `tfc:farmlands`), миксин на `BasketHarvestHelper.tryHarvest` (сбор корзиной проверяет приват через `Level.mayInteract` + `BlockEvent.BreakEvent`, у двухблочного льна — обе половины), вкладка креатива по тегу `floraexpansion:empirecraft_visible`, семена льна у странствующего торговца (`ItemCost` вместо `ItemStack` в `MerchantOffer`) |
Сборка всех: `cd neoforge && for m in provenance end-removal content-trim overgeared-trim civic-events town-menu-art content-policy locks survival-overhaul ore-retrogen workshop-balance; do python3 build.py $m; done`.

Проверки данных пака: `python3 generate_connection_tags.py --check` → `CONNECTION_TAGS_PASS`; `handbook` собирается `python3 build-neoforge.py` в `handbook/`.

`death-screen` собирается своим скриптом: `cd death-screen && python3 build-neoforge.py` (оверлей кладёт jar сразу в `121-neoforge/mods/`).

Отброшено при переносе (нет API в NeoForge 21.1): ремап старых id через `MissingMappingsEvent`
в `end-removal` и `content-trim`, `RemovedMappings` в `overgeared-trim`. Старые миры с этими
предметами получат пустые стаки — если это важно, делать через датафикс, а не в моде.
Из `flora-integration` отброшена подстилка из листьев: миксин был на `ua.empirecraft.leaves.SeasonalLeaves`,
а мода `leaves` в паке 1.21.1 нет — подстилку теперь даёт сам TFC.

Каталоги датапаков 1.21: `recipes/` → `recipe/`, `tags/items/` → `tags/item/`,
`tags/blocks/` → `tags/block/`, условия `forge:*` → `neoforge:*`.


## Что выяснено по API (важно для следующих модов)

- `net.minecraftforge.*` → `net.neoforged.neoforge.*`; `net.minecraftforge.eventbus` → `net.neoforged.bus`.
- `@Mod.EventBusSubscriber` больше нет: `@EventBusSubscriber(modid = ID, bus = EventBusSubscriber.Bus.GAME)` из `net.neoforged.fml.common`.
- `ForgeRegistries.ITEMS` → `BuiltInRegistries.ITEM` (и так для BLOCK, ENTITY_TYPE).
- `ItemStack.getOrCreateTag()/getTag()` удалены: `DataComponents.CUSTOM_DATA` + `CustomData.of(tag)` / `data.copyTag()`.
- `MissingMappingsEvent` в NeoForge 21.1 отсутствует — моды, которые на нём держались (`spawn-native`, часть `end-removal`), требуют другой механики (миграция через `IdMappingEvent`/датафикс, либо отказ от миграции старых миров).
- SRG-имена вида `m_269226_` в миксинах не работают: NeoForge 21.1 использует официальные имена, миксины надо переписать на читаемые методы.

## Immersive Tanning 1.4.0 — порт

Собран в `neoforge/immersive-tanning` из официальных исходников `otectus/ImmersiveTanning` 1.4.0 (MIT, `LICENSE` сохранён), 167 java-файлов. Компиляция доведена с 185 до 0 ошибок: loot-функции и loot-модификаторы переведены на `MapCodec` (новый `ModLootFunctions`), `BuiltInRegistries` вместо `Registries`, `saveAdditional/loadAdditional(HolderLookup.Provider)` и `getUpdateTag(Provider)` у четырёх блок-энтити, `codec()` у трёх станций, `useItemOn`/`ItemInteractionResult`, `ResourceLocation.parse/fromNamespaceAndPath`, компоненты предметов вместо `DyeableLeatherItem`/`getEquipmentSlot()`, торговцы на `ItemCost`, свой `VanillaGui.nineSlice` вместо `blitNineSliced`, JEI 19 (`RecipeHolder.value()`), Jade 15, лут-удача читается с оружия убийцы, `Stacks` для NBT предметов.

`META-INF/neoforge.mods.toml` написан заново (в шаблоне были `${mod_id}`, `forge_version_range`), `pack.mcmeta` → `pack_format 34`, миксины на `JAVA_21`.

Артефакт: `immersive-tanning-1.4.0-empirecraft.1.jar` — 944 495 байт, sha256 `74b49202…`. В игре не проверялся.

Увага: у `121-neoforge/mods/` лежить попередня збірка того ж імені (sha256 `910755f0…`) зі старим
шаблонним `META-INF/mods.toml` (`${mod_id}`) — її треба замінити файлом `74b49202…`, інакше мод не завантажиться.

## Порядок дальнейшего переноса

Готовы моды из таблицы выше. Дальше по возрастанию:

1. `combat-fixes` переносить не нужно: это тестовый стенд (`empirecraft_combat_test`), а не мод — он поднимает сервер и проверяет поведение `armory` и Towny.
2. Средние: `immersive-crafts` (169), `client-debug` (544), `claim-guard` (670), `world-rules` (1204).
3. Крупные: `armory`, `casting`, `pack-fixes`, `bridge`, `towny-recruits` (7498).
4. Корабельный мод флагов — по `SHIP-FLAGS.md`, цепляется к Sable (`dev.ryanhcode.sable.api.*`).

### Immersive Smithing 1.3.1 — оценка объёма

Сборки под 1.21.1 NeoForge нет ни на Modrinth (поиск по `immersive smithing` даёт только чужие моды), ни на CurseForge по прошлой проверке, поэтому серия переносится из jar 1.20.1. Замер по `mods/immersive-smithing-1.3.1.jar`: 434 класса, 5,5 МБ, 151 класс ссылается на `net/minecraftforge`, 74 — на `net/minecraft/client`. Значит это не патч, а полный перенос мода: вручную или декомпилятором, с переписыванием регистрации на `DeferredRegister` NeoForge, сети на `PayloadRegistrar`, а клиентской части — отдельно. Разблокирует `armory`, `forging` и патч `chinese-weapons`.

**Порт начат** в `neoforge/immersive-smithing` (в репозитории модов, коммит `fdef890`):

- взяты официальные исходники автора `otectus/ImmersiveSmithing` 1.3.1 (GPL-3.0, `LICENSE` на месте) вместо декомпиляции — 267 java-файлов;
- поднята сборка Gradle + ModDevGradle 2.0.149 на NeoForge 21.1.268 / Java 21, SDK скачивается сама;
- переписаны все Forge-импорты, `DeferredRegister`/`DeferredHolder`, `BuiltInRegistries`, `ModConfigSpec`, `EventBusSubscriber`, `DistExecutor` (удалён) → `FMLEnvironment.dist`;
- сеть переведена на payload-API: 15 пакетов стали `CustomPacketPayload` с `Type`/`StreamCodec`, `handle(IPayloadContext)`, регистрация через `RegisterPayloadHandlersEvent`, отправка через `PacketDistributor`;
- `compileJava` уже доходит до javac: **313 ошибок** осталось (было 898 в самом начале). Что снято по пути: `Recipe#getId()` (id теперь в `RecipeHolder`, добавлена карта `SmithingData.idOf`), NBT → `DataComponents`+`CustomData` (`StackData`/`Parse`/`Buf`), Forge-capability → `RegisterCapabilitiesEvent`, условия данных → кодек `MapCodec` (`ModVersionCondition`), `ToolActions` → теги `c:tools/*`, клиентский `VertexConsumer` → `addVertex`/`setColor`. Остаток и порядок работы — в `neoforge/immersive-smithing/PORT-NOTES.md`.

**Порт собран.** `mods/immersive-smithing-1.3.1-empirecraft.1.jar` — 1 624 168 байт, sha256 `feec664e…3f07`, 336 классов, лицензия автора GPL-3.0 сохранена и лежит в jar (`LICENSE`), `META-INF/neoforge.mods.toml` и `immersive_smithing.mixins.json` (JAVA_21) на месте. `verify_pack.py` → `PACK_VERIFY_PASS`. Закрыто по пути к нулю ошибок: Guava 20 из classpath (теневой `Predicate` в самом jar NeoForge), GUI-слои (`RegisterGuiLayersEvent` + `GuiLayer(GuiGraphics, DeltaTracker)`), `RecipeHolder.value()` во всех рецептных путях, `Item.TooltipContext`-тултипы, `MapCodec` для loot-модификатора, `ItemCost` у торговцев, `TriState` вместо `Event.Result`, `DataComponents.CUSTOM_NAME` вместо `setHoverName`, `ItemStack.save(Provider, Tag)`, новый `VertexConsumer`, `EditBox.tick` удалён, `blitNineSliced` заменён своим `VanillaGui.nineSlice`, миксин QuickSwap (мод отсутствует в паке) удалён; привязка серверного конфига идёт через `net.neoforged.fml.config.LoadedConfig` по reflection, потому что интерфейс sealed. В игре не проверялось.

## Корабельный стек (замена Valkyrien Skies)

| мод | статус |
|---|---|
| `create-aeronautics-bundled-1.21.1-1.3.3` | **в паке**, несёт внутри Aeronautics, Simulated, Offroad |
| `sable-neoforge-1.21.1-2.0.6` | **в паке**; внутри уже veil 4.3.2 и sable_rapier — отдельные veil/imguimc не ставить, будет дубль modId |
| `create_atmospherics-2.1.0` | **в паке**, требует Sable `[2.0,2.1)` |
| `highseas-0.2.2` | **в паке**, требует Sable `[1.2.1,)` |
| `chineseweapons-neoforge-1.21.1-1.2.2.2` | **в паке**, наш патч поверх него ждёт `armory`/`forging` |

Система флагов переносится позже и цепляется к Sable, см. `SHIP-FLAGS.md`.

## Заблокировано отсутствием базовых модов на 1.21.1

| мод | чего ждёт |
|---|---|
| `chinese-weapons` | `armory` и `forging` — патч их предметов; апстрим `chineseweapons` 1.21.1 в паке |
| `armory`, `forging` | Immersive Smithing: сборки 1.21.1 не существует (проверено на CurseForge — только 1.20.1); наш порт `mods/immersive-smithing-1.3.1-empirecraft.1.jar` собран под NeoForge 21.1 и проходит `verify_pack.py`, в игре не проверялся |
| `accurate-hitboxes` | патч выброшен: он правил геометрию китов Wonderous Sea (`BetterCombatGeometry`), а этот мод из пака исключён; апстрим `accurate_hitboxes-2.1.1` стоит в паке без патча |
| `claim-guard`, `pack-fixes`, `bridge`, `towny-recruits` | `townyforge`/`FleetNative` — бридж на Bukkit, переносится на Towny напрямую |
| `world-rules`: `NaturalRenewal`, `PvpMigration` | участковое семплирование и миграция приватов — нужен Towny 1.21.1; ядро правил уже в паке |

Мир пересоздаётся, поэтому миграцию старых id (`MissingMappingsEvent`, датафиксы) не делаем нигде.

## Immersive Jewelry — порт в работе

Апстрим 1.20.1 (otectus/ImmersiveJewelry) в рабочей копии `/tmp/rev/Empirecraft/neoforge/immersive-jewelry`, 325 файлов. Ошибок компиляции: 1147 → 362 за проход.

Закрыто механикой: `net.minecraftforge.*` → `net.neoforged.neoforge.*` по факту наличия классов; `ForgeConfigSpec` → `ModConfigSpec`; `MinecraftForge.EVENT_BUS` → `NeoForge.EVENT_BUS`; `DeferredHolder<T>` → `DeferredHolder<R, T>` (56 мест); `LivingHurtEvent` → `LivingDamageEvent.Pre` (`getNewDamage`/`setNewDamage`); `TickEvent.PlayerTickEvent` → `PlayerTickEvent.Post`; `LootingLevelEvent` (в 1.21 его нет) → `LivingDropsEvent` с добавочным дропом 10% за уровень; `ItemStack.isSameItemSameTags` → `isSameItemSameComponents`; GeckoLib 3 → 4 (`core.animation.*` → `animation.*`, `core.animatable.*` → `animatable.*`); NBT стека через `util/Stacks` (`CUSTOM_DATA`), block-entity `saveAdditional`/`loadAdditional` с `HolderLookup.Provider`; `DistExecutor` → `util/Side.whenClient`.

Сеть: `ModNetwork` переписан на `RegisterPayloadHandlersEvent` + `CustomPacketPayload`/`StreamCodec`/`PacketDistributor`, все 11 пакетов и точки отправки переведены, protocol `5` сохранён.

Выброшено: `client/compat/ponder` (демонстрации) и `client/presentation/anim` (позы playerAnimator) — под NeoForge 1.21.1 ни Ponder, ни playerAnimator не собираются и в паке их нет; `OptionalLibraries` теперь всегда `false`.

Осталось до сборки: `capabilities` (BuiltinSlots и др. — в 1.21 нет `LazyOptional`/`ICapabilityProvider`, нужен `RegisterCapabilitiesEvent`), `ICondition`/`IConditionSerializer` рецептов, `LegacyJewelcraft`, `client/workstation/render/Hands`, `particle/GemParticleOptions`, `effect/builtin/AttributeEffect`, `recipe/ModConditions`. Jar не собран, в игре не проверялся.
