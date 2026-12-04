# Система корабельных флагов: что переносим на 1.21.1 NeoForge

**Статус: ядро перенесено** — мод `empirecraft_flags` (jar `empirecraft-flags-1.0.0.jar`) собирается против Sable 2.0.6: блок `naval_flag`, режимы `PIRATE`/`PEACEFUL`/`STATE`, ширина по корпусу, «честный» флаг только при чистой ткани, привязка к подуровню через `SubLevelContainer`. Ниже — исходная спецификация.

Флаги — единственное из корабельного стека `vs_sails` + Valkyrien Skies, что нельзя
просто выбросить: на них держится PvP-консент, нейтралитет в своих водах и «скрытый
флаг = пират». Ниже — полная выжимка из кода 1.20.1 (репозиторий `2sparta/Empirecraft`,
ветка `main`, коммит `be2de64`), чтобы переносить не по памяти.

Всё остальное из этой ветки пака выброшено: `vs_sails`, `valkyrienskies`,
`empirecraft-ship-physics`, `empirecraft-ship-cannons`. Физику даёт связка
**Create: Aeronautics** (`create-aeronautics-bundled-1.21.1-1.3.3`) + **Sable 2.0.6**
+ **Create: Atmospherics 2.1.0** + **High Seas 0.2.2** — они уже лежат в `mods/`.
Мод флагов цепляется к Sable (`dev.ryanhcode.sable.api.*`), а не к VS.

## 1. Модель данных

`engagment/.../CombatPolicy.java:5`

```java
public enum Flag { PEACEFUL, STATE, PIRATE, NONE }
```

`NONE` — техническое значение для не-корабельных участников; при загрузке любого
флага `NONE` превращается в `PIRATE`. Правило: нет флага = пират.

`engagement/.../NavalFlags.java:52` — `FlagEntity extends BlockEntity`, NBT:

| тег | тип | смысл |
|---|---|---|
| `Mode` | строка enum | что выставил игрок |
| `Effective` | строка enum | что реально действует после проверок |
| `Kind` | строка | `"banner"` или `"painting"` для `STATE` |
| `Payload` | строка | сериализованный баннер (SNBT) или id картины |
| `Hash` | строка | хеш утверждённого дизайна нации |
| `Nation` | строка | нация, которой принадлежит флаг |
| `Width` | int | ширина полотна в блоках |
| `Ship` | long | id корабля |

Блок `naval_flag` — `BaseEntityBlock` с одним свойством `FACING`
(`NavalFlags.java:37`), хитбокс `Block.box(6,0,6,10,16,10)`, рендер
`ENTITYBLOCK_ANIMATED`. Ставится только на палубу корабля (`ShipProtection.ship`).

Ширина полотна зависит от размера корпуса (`CombatPolicy.flagWidth`, строка ~37):

```java
size < 12 -> 2;  size < 32 -> 4;  size < 64 -> 6;  иначе -> 8
```

где `size = max(длина, ширина)` по AABB корабля. Пересчитывается каждый тик в
`NavalFlags.effective` и пишется обратно в блок.

## 2. Правила боя (`CombatPolicy.decide`)

Сторона боя (`Side`) собирается из: типа участника (корабль/окружение/игрок),
флага, «укрыт ли» (`sheltered` — стоит в своих/союзных водах), активен ли бой.

```
self                                   -> урон разрешён, без боя
участник недоступен (asset && !ready)  -> запрет
корабль PEACEFUL vs корабль PEACEFUL   -> запрет (даже в открытом море)
окружение                              -> урон, если цель не sheltered
никто не в бою и не asset              -> обычный урон
атакующий STATE + sheltered, цель не PIRATE -> запрет (нейтралитет)
цель sheltered, кроме PIRATE->STATE    -> запрет урона, посадка разрешена
иначе                                  -> полный бой
```

`Side.sheltered` (`CombatPolicy.java:16`):

```java
kind != SHIP || flag == PIRATE -> false
water == OWN || water == ALLIED || (flag == PEACEFUL && water == NEUTRAL)
```

Воду для точки отдаёт Towny через рефлексию: `Government.point(level, town, x, z)`
→ `OWN / ALLIED / NEUTRAL / FOREIGN`. Кэш — на один тик (`Government.read`).

## 3. Видимость полотна

Два независимых правила, оба обязательны.

`NavalFlags.visible` (`NavalFlags.java:89`) — «полотно не должно проходить сквозь блоки»:
перебирает сетку `width × width/2`, для каждой точки смотрит, воздух ли блок и не
перекрыт ли луч до неё. Любая преграда → флаг считается скрытым.

`pack-fixes/.../FlagClearance.java` — «что если полотно качнулось на ветер»:
строит направление по ветру, проверяет те же точки уже вдоль реального положения
ткани и лучи `CombatRaycast.firstIgnoring(...)`. Подключается миксином
`pack-fixes/.../mixin/NavalFlagVisibilityMixin.java` в хвост `visible`.

Итог в `NavalFlags.effective`:

```java
Flag mode = PIRATE;
if (flag != null) { ... width ... ; if (state && visible(...)) mode = flag.mode; }
```

То есть `STATE` подтверждается только если нация существует, хеш дизайна совпадает
и `PaintingDesign.valid(kind, payload, hash)`. Иначе — пират.

Правка флага (`NavalFlags.configure`, `NavalFlags.java:120`) запрещена, если:
- игрок не экипаж/не управляет кораблём (`Government.controls`);
- корабль выставлен на продажу (`locked`);
- идёт бой или к кораблю летит снаряд — нельзя сбросить флаг на `PEACEFUL`;
- `STATE` без утверждённого дизайна нации;
- полотно не видно.

## 4. Ветер

`pack-fixes/.../FlagWind.java` — чистая математика без зависимостей от MC:
`yaw(x,z,fallback)` (Minecraft крутит +X к −Z при положительном Y), `wrap(angle)`,
и `FlagWind.Turn` — экспоненциальное сглаживание поворота с шагом ≤ 0.25 с.

`pack-fixes/.../client/NavalFlagWind.java` — берёт силу и направление ветра
(`WindManager` из `vs_sails`), переводит в систему корабля и подставляет в `Turn`.
Подключается миксином `NavalFlagRendererMixin` (редирект поворота PoseStack).

`FlagWind` переносится как есть — это единственный кусок, не завязанный ни на VS,
ни на Sails.

## 5. Клиентский рендер

`engagement/.../client/FlagRenderer.java` — `BlockEntityRenderer<FlagEntity>`:
- `shouldRenderOffScreen = true`, `getViewDistance = 192`;
- ткань рисуется 16 полосами, синусоидальный «изгиб» по времени;
- `STATE` + `painting` — текстура из Immersive Paintings (рефлексия);
- `STATE` + `banner` — базовый цвет + слои узоров, как ванильный баннер;
- остальное — `textures/flag/peaceful.png` или `pirate.png`;
- сверху короткий наконечник древка (саму мачту ставит игрок).

## 6. Что именно завязано на Valkyrien Skies

Только эти места — их и надо переписать под Sable:

| файл | зависимость | чем заменить |
|---|---|---|
| `NavalFlags.visible` | `ship.getShipAABB()`, `CombatRaycast.worldPoint` | AABB из Sable, трансформ ship→world |
| `NavalFlags.effective` | `LoadedServerShip` | `dev.ryanhcode.sable.api` ship handle |
| `NavalFlags.invalidate` | `ShipProtection.ship` (vs_sails) | поиск корабля под блоком в Sable |
| `FlagClearance` | `ServerShip`, `WindManager`, `ServerWindManager` | Sable transform + свой ветер |
| `NavalFlagWind` | `VSGameUtilsKt`, `ClientShip`, `WindManager` | Sable client transform + свой ветер |
| `Government` | `FleetNative` (vs_sails) | рефлексия в Towny напрямую |
| `CombatRaycast` | `worldPoint(ship, Vec3)` | Sable transform |

`FlagWind`, `CombatPolicy` (кроме `sheltered`, ему нужен только Towny), `PaintingDesign`,
`FlagRenderer` (кроме `WorldToShip`) переносятся без изменений API.

## 7. Порядок переноса

1. `FlagWind` — копия, 19 строк, без зависимостей.
2. `CombatPolicy` + `Government` — отвязать от `FleetNative`, оставить Towny.
3. `NavalFlags` блок/предмет/BlockEntity — на NeoForge `DeferredRegister`
   (`net.neoforged.neoforge.registries.DeferredRegister`), `Flag` как есть.
4. `visible` / `FlagClearance` — на AABB и трансформы Sable.
5. `FlagRenderer` + ветер на клиенте — последним, когда есть Sable client ship.

Источники в 1.20.1: `engagement/src/main/java/ua/empirecraft/engagement/{NavalFlags,CombatPolicy,Government,PaintingDesign,CombatRaycast}.java`,
`engagement/src/main/java/ua/empirecraft/engagement/client/FlagRenderer.java`,
`pack-fixes/src/main/java/ua/empirecraft/packfixes/{FlagWind,FlagClearance}.java`,
`pack-fixes/src/main/java/ua/empirecraft/packfixes/client/NavalFlagWind.java`,
`pack-fixes/src/main/java/ua/empirecraft/packfixes/mixin/**`.
