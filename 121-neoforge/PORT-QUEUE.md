# Черга переносу на 1.21.1 NeoForge

Стан на цей захід. «Портировано» = jar зібраний і стоїть у `mods/` (або в `neoforge/<dir>/dist`).
Розмір — файли Java у джерелі.

## Уже в пакеті

`empirecraft_flags`, `flora-rules`, `workshop`, `world-rules`, `immersive-smithing`,
`wildlife` (колишні `fauna` + `flora-integration`), `locks` (колишній `locks-compat`),
`no-end`, `content-policy`, `content-trim`, `survival`, `provenance`, `civic`, `menu-art`,
`handbook`, `accurate-hitboxes`, `block-connections`, `empirecraft-stamina`, `death-screen`,
`layered-armor`, `alexs-wildlife`.

## Відпали разом зі зміною світу

`earth-geography`, `seasonal-world`/`seasonal-calendar`, `seasonal-leaves`, `ore-retrogen`,
старі заміни блоків у `content-policy`: усе це тепер дає TFC: Real World + TFC (див.
`TFC-REAL-WORLD.uk.md`).

## Towny: що можна перенести, а що ні

Towny — це Bukkit-плагін, а пак — чистий NeoForge. Тому все, що компілюється проти
`org.bukkit`/`com.palmergames`, на ньому не працює:

| система | Bukkit-файлів | статус |
|---|---|---|
| `feudal` (126 файлів) | 50 | плагін, не переноситься |
| `towny-recruits` (116) | 8 + Towny API | плагін+мод для Mohist, не переноситься |
| `claim-guard` (27) | 12 + Towny API | серверний мод для Mohist, не переноситься |
| `chat-channels` (10) | 1 | плагін ChatPlus, не переноситься |
| `titles` (3) | 2 | плагін, не переноситься |

Переносні без Bukkit:

- `bridge`/`empirecraft_townymap` (84 файли, 5839 рядків) — клієнтський JourneyMap-міст;
  дані про міста/флот/ринок приходять по мережі, Towny-API в коді немає. Залежність —
  JourneyMap 6.0.10 (у пакеті). **Наступний великий порт після Tanning/Jewelry.**
- `town-menus` (4 файли, 1317 рядків) — екрани міста/ринку/гільдії. **Портировано мережу**:
  `SimpleChannel` замінено на NeoForge payloads (`RegisterPayloadHandlersEvent`, `CustomPacketPayload`,
  `StreamCodec`, `PacketDistributor`), сесії з токеном/ре revision/лімітом запитів збережено,
  `ForgeRegistries` → `BuiltInRegistries`, `mouseScrolled`/`renderBackground` під 1.21.
  Jar: `empirecraft-town-menus-3.0.0.jar` (47 005 байт, sha256 `58edbdca…`) — у `mods/` **не** ставив:
  меню без перенесеного `bridge` (Towny-дані) нічого не показують.

## Моди, розблоковані Immersive Smithing (GPL-3.0, автор otectus)

| мод | файлів | рядків | стан |
|---|---|---|---|
| `immersive-tanning` 1.4.0 | 194 | 31 493 | **портовано**: 0 помилок компіляції, jar 944 495 байт, sha256 `74b49202…`. `META-INF/neoforge.mods.toml` переписано, `pack_format 34`, миксини `JAVA_21` |
| `immersive-jewelry` 1.3.0 | 325 | 38 523 | **оцінено**: механічний прохід (Forge→NeoForge, `DeferredHolder`, `ResourceLocation`, `BuiltInRegistries`) зменшив 1690 → 1461 помилок. Лишилось: `ForgeConfigSpec` (102), генерики `DeferredHolder` (64), forge-події (43+), `MinecraftForge` (27), решта `cannot find symbol` (577). Залежності для компіляції: GeckoLib, Curios, Patchouli, Ponder, PlayerAnimator, Diegesis (остання — `implementation`-залежність автора; наявність під 1.21.1 не перевірена) |

## Інше, що ще не перенесено (NeoForge-сумісне)

| мод | файлів | нотатка |
|---|---|---|
| `tfc-integration` | 39 | зв'язка TFC з нашим контентом (землеробство, матеріали) |
| `armory` | 31 | зброя/броня; 1 Bukkit-файл — вирізати |
| `forging-balance` | 30 | баланс кузні, частково перекрито `workshop` |
| `gameplay-interactions` | 28 | дрібні взаємодії |
| `create-posters` | 26 | постери Create |
| `casting` | 22 | лиття |
| `pack-fixes` | 23 | збірка дрібних фіксів паку |
| `potato-client` | 14 | клієнтські налаштування слабких ПК |
| `kitchen-fixes` | 11 | кухня |
| `steel-lockpicking` | 10 | зламування; перекрито `locks` — перевірити перед портом |
| `chinese-weapons` | 9 | зброя |
| `siegeworks` | 9 | патч до мода Siegeworks |
| `horse-genetics` | 5 | генетика коней |
| `weaversparadise-integration` | 7 | інтеграція |
| `drinks-balance` | 3 | напої |
| `immersive-crafts` | 2 | дрібні рецепти |
| `ottoman` | 2 | контент османів |
| `thirtyyearswar-integration` | 2 | інтеграція |
| `gardentrails-integration`, `trmt-compat`, `spawn-native` | 1–2 | дрібні |
| `create-posters`, `chinese-weapons` | — | перевірити ліцензії перед вмиканням |

## Свідомо не переносимо

`knockedback` (замінено `DownedState`), `sails`, `ship-physics`, `ship-cannons` (замінено
Sable + Create Aeronautics), `overgeared-trim` (немає мода `overgeared` у пакеті).
