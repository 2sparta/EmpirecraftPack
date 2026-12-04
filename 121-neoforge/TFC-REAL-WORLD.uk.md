# Генерація світу на TFC: Real World

Мод `TFC-Real-World-NeoForge-1.21.1-4.2.3.jar` (MIT, `tfc_real_world`) замінює генерацію
світу: рельєф, континенти, гори, річки, озера, вулкани, тектоніку й клімат він бере з
реальних карт (проєкція Equal Earth), а не з процедурних шумів. Усі старі саморобні шари
генерації з цього паку знято з обліку — їх більше не портуємо.

## Що замінює собою що

| було (наш код / конфіг) | стало (TFC: Real World) |
|---|---|
| `earth-geography` — координати, проєкція, 1:500 | `map_profile = "default:full_equal_earth"`, `EQUAL_EARTH`, `horizontal_scale`/`vertical_scale` з профілю |
| `earth-geography` — кліматичні пояси, сезонна амплітуда | `climate_from_map = true` (температура, опади, дисперсія з карт); сезони — TFC |
| `earth-geography` — ґрунти й геологічні провінції | `tectonics_from_map = true` + будівники поверхні TFC |
| `earth-geography` — рівень моря, материки | `continent_from_map`, `finite_continents = false` |
| `seasonal-world` / `SereneSeasons` + наші сезонні теги | викинуто: пори року й клімат тепер у TFC/моді, конфліктних сезонів немає |
| `ore-retrogen` — докручування руди у старі чанки | не потрібен: світ створюється заново |
| `content-policy` — заміна блоків/предметів | не портується: світ генерує TFC, замінювати нема чого (лишаються тільки заборони) |

## Наші правила, які лишились і працюють поверх

- `empirecraft_flora` — льон росте лише на TFC-ріллі за температури 5…27 °C і вологості ≥ 20.
  Він читає `Climate.getInstantTemperature`, який цей мод перекриває своїм міксином, тож
  пороги автоматично рахуються від реальної карти, а не від старих смуг.
- `empirecraft_world_rules`, `empirecraft_workshop`, `empirecraft_flags`, `empirecraft_handbook` —
  від генерації не залежать.

## Тварини й дикі рослини

Стару механіку «регіон + клімат» (наші `fauna`, `earth-geography` і `flora-integration` з
`nearby-fauna.json`, полігонами й `plants.csv`) перенесено в новий мод
`empirecraft-wildlife-1.0.0.jar` (`mods/`, вихідники — `neoforge/wildlife`):

- **Тварини.** Кожні 30 с навколо гравця кидається сезонний шанс із таблиці (33 види з
  alexsmobs, naturalist, ecologics, spawn), і група з'являється лише там, де TFC-температура
  й опади попадають у конверт виду. Природні спавни тих самих видів поза конвертом
  скасовуються (`FinalizeSpawnEvent`), щоб регіони не змішувались. Полігони широти/довготи
  більше не потрібні: клімат дає `Climate.getInstantTemperature` — тобто карти TFC: Real World.
- **Рослини.** Дикі культури з `plants.csv` (32 блоки) самі проростають навколо гравця лише у
  свій клімат і сезон (весна–осінь), на траві/піску/снігу, з перевіркою `canSurvive`.
- **Сезон** береться з календаря TFC (`Calendars.get(level).getAbsoluteCalendarMonthOfYear()`),
  тому збігається з тим, що бачить TFC.
- Правила лежать у `wildlife_rules.json` усередині jar; `config/empirecraft_wildlife.json`
  повністю їх перекриває. Види/блоки, яких немає в пакеті, відсіюються при завантаженні.

## Сезони й SereneSeasons

- Пори року тепер веде календар TFC (12 місяців, 4 сезони), а сезонна температура —
  кліматична модель TFC, у яку TFC: Real World підставляє реальні карти. `SereneSeasons`
  викинуто разом із `GlitchCore`, `config/sereneseasons` і тегами — конфліктних сезонів немає.
- **LSO (Legendary Survival Overhaul)** від цього не ламається: у нього є вбудована інтеграція
  з TFC (`TerraFirmaCraftUtil` / `TerraFirmaCraftModifier`) — за наявності TFC він бере
  температуру світу з TFC, а не з SereneSeasons, і множник `tfcTemperatureMultiplier`
  лишається типовим (1.0). СеринеСезонс-картки сезонів у LSO просто не з'являються.
- Інші моди з тегами `data/sereneseasons` (Farmer's Delight, Rustic Delight, Fruits Delight,
  Garden Trails, Dumplings) містять лише необов'язкові теги — без моду вони ігноруються,
  жорстких залежностей у їхніх `mods.toml` немає.

## Конфіг

`config/tfc_real_world/common.toml` — шаблон, який мод копіює у
`<world>/serverconfig/tfc_real_world/server.toml`:

- `map_profile = "default:full_equal_earth"` — уся планета, 40 000 блоків по довготі (−170…190°),
  20 000 по широті, тобто ~111 блоків на градус;
- `spawn_mode = "GEOGRAPHIC"`, центр — Стамбул (28.9784° E, 41.0082° N);
- `continent_from_map`, `lakes_from_map`, `tectonics_from_map`, `volcanoes_from_map`,
  `rivers_from_map`, `climate_from_map` — усі `true`;
- `canyons_not_volcanic = true`, `flat_bedrock = true`, `finite_continents = false`.

Щоб повернути щільність старого атласу 1:500 (204.8 блока на градус), у
`[generation_modes]` додають `horizontal_scale = 73728` і перевіряють, що `vertical_scale`
лишається 20000. Змінювати це треба до створення світу.

## Порядок перевірки

1. `python3 verify_pack.py` — склад паку й залежності.
2. Створити новий світ у грі: у списку типів світу з'являється TFC: Real World, профіль
   «default:full_equal_earth».
3. Спавн перевірити очима: координати Стамбула, клімат — середземноморський, а не пустеля.
4. `F3` на кордонах профілю (±170° довготи) — світ не має обриватись урвищем.

## Що ще не зроблено

- У грі не перевірялось: пак лише проходить `verify_pack.py`.
- Старий світ не мігрує — його треба пересоздавати (клімат і координати в чанках інші).
- Датапак-профілі мода (`data/tfc_real_world/profiles/default/*`) не змінювали.
