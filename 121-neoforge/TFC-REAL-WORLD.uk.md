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
