#!/usr/bin/env python3
"""Generate TFC biome-region tags and redirect mod spawn/feature tags onto them.

TFC biomes only describe landform and climate, not geography, so every mod that
targets vanilla biome tags (#minecraft:is_forest, minecraft:plains, ...) never
fires in a TFC: Real World map. This script writes:

* empirecraft: region tags over TFC biome ids (temperate, tropical, arid, cold,
  shallow_ocean, deep_ocean, shore, wetland, river_lake, mountains, land, all_tfc);
* overrides of mod-owned biome tags (naturalist, floraexpansion, fruitsdelight,
  gardentrails, vinery, farmersrespite, rusticdelight, aeronauticswinds, spawn)
  pointing at those regions;
* overrides of every biome modifier that hardcodes vanilla biome ids.
"""
import json
import re
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'kubejs', 'data')
MODS = os.path.join(ROOT, 'mods')

B = lambda *names: ['tfc:' + n for n in names]

GROUPS = {
    'deep_ocean': B('deep_ocean', 'deep_ocean_atolls', 'deep_ocean_trench',
                    'ocean_ridge', 'oceanic_volcanic_arc'),
    'shallow_ocean': B('ocean', 'ocean_atolls', 'ocean_reef', 'embayments',
                       'tidal_flats', 'rocky_shores', 'sea_stacks', 'coastal_dunes',
                       'terrace_lower', 'terrace_upper', 'volcanic_island',
                       'volcanic_mountain_islands', 'sunken_shield_volcano',
                       'guano_island', 'setback_cliffs', 'shield_volcano_shore',
                       'old_shield_volcano_shore'),
    'shore': B('coastal_dunes', 'shore', 'rocky_shores', 'sea_stacks', 'guano_island',
               'tidal_flats', 'terrace_lower', 'terrace_upper', 'setback_cliffs',
               'shield_volcano_shore', 'old_shield_volcano_shore', 'ice_sheet_shore',
               'embayments', 'salt_marsh'),
    'river_lake': B('river', 'river_valley', 'lake', 'meltwater_lake', 'mountain_lake',
                    'oceanic_mountain_lake', 'old_mountain_lake', 'plateau_lake',
                    'rift_lake', 'subglacial_lake', 'tower_karst_lake',
                    'volcanic_mountain_lake', 'volcanic_oceanic_mountain_lake'),
    'wetland': B('salt_marsh', 'tidal_flats', 'mud_flats', 'embayments', 'river',
                 'river_valley', 'lake', 'meltwater_lake', 'rift_lake', 'plateau_lake',
                 'tower_karst_lake', 'mountain_lake', 'oceanic_mountain_lake',
                 'old_mountain_lake', 'volcanic_mountain_lake',
                 'volcanic_oceanic_mountain_lake', 'subglacial_lake'),
    'tropical': B('cenote_canyons', 'cenote_highlands', 'cenote_hills', 'cenote_plains',
                  'cenote_plateau', 'cenote_rolling_hills', 'doline_canyons',
                  'doline_highlands', 'doline_hills', 'doline_plains', 'doline_plateau',
                  'doline_rolling_hills', 'shilin_canyons', 'shilin_highlands',
                  'shilin_hills', 'shilin_plains', 'shilin_plateau', 'tower_karst_bay',
                  'tower_karst_canyons', 'tower_karst_highlands', 'tower_karst_hills',
                  'tower_karst_plains', 'extreme_doline_mountains',
                  'extreme_doline_plateau', 'volcanic_island',
                  'volcanic_mountain_islands'),
    'arid': B('badlands', 'burren_badlands', 'burren_badlands_tall', 'burren_plains',
              'burren_plateau', 'burren_roche_moutonee', 'buttes', 'canyons',
              'low_canyons', 'stair_step_canyons', 'whorled_canyons', 'mesas', 'hoodoos',
              'dune_sea', 'grassy_dunes', 'mud_flats', 'salt_flats', 'salt_marsh',
              'rocky_plateau'),
    'cold': B('glaciated_mountains', 'glaciated_oceanic_mountains',
              'glaciated_shield_volcano', 'glaciated_volcanic_mountains',
              'glaciated_volcanic_oceanic_mountains', 'glacially_carved_mountains',
              'glacially_carved_oceanic_mountains',
              'glacially_carved_volcanic_mountains',
              'glacially_carved_volcanic_oceanic_mountains', 'ice_sheet',
              'ice_sheet_edge', 'ice_sheet_mountains', 'ice_sheet_mountains_edge',
              'ice_sheet_oceanic', 'ice_sheet_oceanic_mountains',
              'ice_sheet_oceanic_mountains_edge', 'ice_sheet_shield_volcano',
              'ice_sheet_shore', 'ice_sheet_tuyas', 'ice_sheet_tuyas_edge',
              'ice_sheet_volcanic_mountains', 'ice_sheet_volcanic_oceanic_mountains',
              'subglacial_lake', 'drumlins', 'tuyas', 'knob_and_kettle',
              'patterned_ground', 'inverted_patterned_ground', 'stone_circles',
              'meltwater_lake'),
    'cold_ocean': B('ice_sheet_oceanic', 'ice_sheet_shore',
                    'ice_sheet_oceanic_mountains', 'ice_sheet_oceanic_mountains_edge',
                    'ice_sheet_volcanic_oceanic_mountains', 'ice_sheet_tuyas',
                    'ice_sheet_tuyas_edge', 'glaciated_oceanic_mountains',
                    'glaciated_volcanic_oceanic_mountains'),
    'mountains': B('mountains', 'old_mountains', 'collisional_mountains',
                   'oceanic_mountains', 'volcanic_mountains', 'volcanic_oceanic_mountains',
                   'glaciated_mountains', 'glaciated_oceanic_mountains',
                   'glacially_carved_mountains', 'glacially_carved_oceanic_mountains',
                   'glacially_carved_volcanic_mountains',
                   'glacially_carved_volcanic_oceanic_mountains', 'ice_sheet_mountains',
                   'ice_sheet_mountains_edge', 'ice_sheet_oceanic_mountains',
                   'ice_sheet_oceanic_mountains_edge', 'ice_sheet_volcanic_mountains',
                   'ice_sheet_volcanic_oceanic_mountains', 'highlands', 'plateau',
                   'plateau_wide', 'rocky_plateau'),
    'temperate': B('plains', 'lowlands', 'rolling_hills', 'hills', 'highlands',
                   'plateau', 'plateau_wide', 'rocky_plateau', 'mountains',
                   'old_mountains', 'collisional_mountains', 'oceanic_mountains',
                   'volcanic_mountains', 'volcanic_oceanic_mountains', 'rift_valley',
                   'river_valley', 'active_shield_volcano', 'ancient_shield_volcano',
                   'dormant_shield_volcano', 'extinct_shield_volcano'),
}

def read_tfc_biomes():
    """Biome ids are read from the TFC jar shipped with the pack."""
    for name in os.listdir(MODS):
        if not name.startswith('TerraFirmaCraft') or not name.endswith('.jar'):
            continue
        with zipfile.ZipFile(os.path.join(MODS, name)) as z:
            return sorted(
                n.split('/')[-1][:-5] for n in z.namelist()
                if n.startswith('data/tfc/worldgen/biome/') and n.endswith('.json'))
    raise SystemExit('TFC jar not found in ' + MODS)


def build_groups():
    biomes = read_tfc_biomes()
    groups = {k: sorted(set(v)) for k, v in GROUPS.items()}
    water = {b.split(':', 1)[1] for g in ('deep_ocean', 'shallow_ocean', 'river_lake',
                                         'shore', 'cold_ocean') for b in groups[g]}
    ice = {b.split(':', 1)[1] for b in groups['cold']
           if b.split(':', 1)[1].startswith(('ice_sheet', 'subglacial'))}
    groups['land'] = sorted('tfc:' + b for b in set(biomes) - water - ice)
    groups['oceanic'] = sorted(set(groups['deep_ocean']) | set(groups['shallow_ocean']) |
                               set(groups['cold_ocean']))
    groups['all_tfc'] = ['tfc:' + b for b in biomes]
    missing = [b for b in biomes
               if not any('tfc:' + b in v for k, v in groups.items() if k != 'all_tfc')]
    assert not missing, 'biomes without a region: %s' % missing
    return groups


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write('\n')


# mod tag -> list of empirecraft groups it should select
TAG_OVERRIDES = {
    'naturalist': {
        'has_alligator': ['wetland', 'tropical'],
        'has_anglerfish': ['deep_ocean'],
        'has_ant_hill': ['tropical', 'arid'],
        'has_bass': ['river_lake', 'wetland'],
        'has_bear': ['temperate', 'cold'],
        'has_black_bear': ['temperate', 'cold'],
        'has_blobfish': ['deep_ocean'],
        'has_bluejay': ['temperate'],
        'has_boar': ['temperate', 'tropical'],
        'has_butterfly': ['temperate', 'tropical', 'arid'],
        'has_canary': ['temperate'],
        'has_capybara': ['tropical', 'wetland'],
        'has_cardinal': ['temperate'],
        'has_catfish': ['river_lake', 'wetland'],
        'has_clam': ['shallow_ocean', 'shore'],
        'has_coral_snake': ['tropical'],
        'has_crab': ['shallow_ocean', 'shore'],
        'has_deer': ['temperate', 'cold'],
        'has_desert_scorpion': ['arid'],
        'has_dragonfly': ['wetland', 'temperate', 'tropical'],
        'has_duck': ['wetland', 'river_lake'],
        'has_elephant': ['tropical', 'arid'],
        'has_finch': ['temperate', 'arid'],
        'has_firefly': ['temperate', 'tropical'],
        'has_giant_isopod': ['deep_ocean', 'shallow_ocean'],
        'has_giraffe': ['arid'],
        'has_great_white_shark': ['deep_ocean', 'shallow_ocean'],
        'has_hedgehog': ['temperate'],
        'has_hippo': ['tropical', 'wetland'],
        'has_jellyfish': ['oceanic'],
        'has_jungle_scorpion': ['tropical'],
        'has_komodo_dragon': ['tropical'],
        'has_lion': ['arid'],
        'has_lizard': ['arid', 'tropical'],
        'has_mammoth': ['cold'],
        'has_mole': ['temperate'],
        'has_ostrich': ['arid'],
        'has_piranha': ['tropical', 'river_lake'],
        'has_rat': ['temperate', 'tropical'],
        'has_rattlesnake': ['arid'],
        'has_ray': ['shallow_ocean', 'deep_ocean'],
        'has_rhino': ['arid', 'tropical'],
        'has_robin': ['temperate'],
        'has_snail': ['temperate', 'wetland', 'tropical'],
        'has_snake': ['temperate', 'tropical', 'arid'],
        'has_sparrow': ['temperate'],
        'has_starfish': ['shallow_ocean', 'shore'],
        'has_tiger': ['tropical'],
        'has_tortoise': ['tropical', 'arid'],
        'has_turkey': ['temperate'],
        'has_vulture': ['arid', 'mountains'],
        'has_whale': ['deep_ocean'],
        'has_zebra': ['arid'],
    },
    'floraexpansion': {
        'has_apple_trees_dark_forest': ['temperate'],
        'has_apple_trees_forest': ['temperate'],
        'has_apple_trees_sparse': ['temperate'],
        'has_blueberry_bushes': ['cold', 'temperate'],
        'has_fallen_giant_cactus': ['arid'],
        'has_fancy_apple_trees_jungle': ['tropical'],
        'has_fancy_apple_trees_rare': ['temperate'],
        'has_giant_cactus': ['arid'],
        'has_needle_litter': ['cold', 'temperate'],
        'has_orchard_cherry_trees': ['temperate'],
        'has_pebble_clusters': ['temperate', 'river_lake', 'shore'],
        'has_prickly_pear_cactus': ['arid'],
        'has_salt_deposit': ['oceanic', 'river_lake', 'arid'],
        'has_salt_formation': ['arid', 'shore'],
        'has_small_cactus': ['arid'],
        'has_wild_flax': ['temperate'],
        'has_wild_strawberries': ['temperate'],
    },
    'farmersrespite': {
        'coffee_biomes': ['tropical'],
        'tea_biomes': ['tropical', 'temperate'],
    },
    'aeronauticswinds': {
        'has_wild_cotton': ['arid'],
        'sea': ['oceanic'],
        'not_sea': ['land'],
        'snowless': ['temperate', 'tropical', 'arid'],
    },
    'fruitsdelight': {
        'plants/apple_biomes': ['temperate', 'tropical'],
        'plants/bayberry_biomes': ['tropical', 'wetland'],
        'plants/blueberry_biomes': ['cold', 'temperate'],
        'plants/cranberry_biomes': ['wetland', 'tropical'],
        'plants/durian_biomes': ['tropical'],
        'plants/fig_biomes': ['temperate'],
        'plants/hamimelon_biomes': ['arid'],
        'plants/hawberry_biomes': ['cold', 'temperate'],
        'plants/kiwi_biomes': ['temperate'],
        'plants/lemon_biomes': ['temperate', 'tropical'],
        'plants/lychee_biomes': ['tropical'],
        'plants/mango_biomes': ['tropical'],
        'plants/mangosteen_biomes': ['tropical'],
        'plants/orange_biomes': ['temperate', 'tropical'],
        'plants/peach_biomes': ['temperate', 'tropical'],
        'plants/pear_biomes': ['temperate'],
        'plants/persimmon_biomes': ['cold', 'temperate'],
        'plants/pineapple_biomes': ['tropical', 'shore'],
    },
    'gardentrails': {
        'has_green_maple': ['temperate'],
        'has_red_maple': ['temperate'],
        'has_orange_maple': ['temperate'],
        'has_geranium_pink': ['temperate'],
        'has_geranium_white': ['temperate'],
        'has_geranium_red': ['temperate'],
        'has_geranium_orange': ['temperate'],
        'has_geranium_purple': ['temperate'],
        'has_geranium_purpleish': ['temperate'],
        'has_mulberry': ['cold', 'temperate'],
        'has_camellia': ['tropical', 'temperate'],
        'has_cypress': ['tropical', 'arid'],
        'has_quetzal': ['tropical'],
        'has_boxwood_bush': ['temperate'],
        'has_ivy': ['temperate', 'tropical'],
        'has_commelina': ['wetland'],
        'has_structure/rotten_trees': ['wetland'],
    },
    'vinery': {
        'spawns_cherry_tree': ['temperate'],
        'spawns_grape': ['temperate'],
        'spawns_jungle_grape': ['tropical'],
        'spawns_savanna_grape': ['arid'],
        'spawns_taiga_grape': ['cold'],
    },
    'rusticdelight': {
        'has_bell_pepper_block_patch': ['tropical'],
        'has_wild_bell_peppers': ['tropical'],
        'has_wild_coffee': ['tropical'],
        'has_wild_cotton': ['temperate', 'tropical'],
    },
    'spawn': {
        'mob_spawns/angler_fish_spawns': ['deep_ocean', 'cold_ocean'],
        'mob_spawns/barracuda_spawns': ['deep_ocean', 'tropical'],
        'mob_spawns/bluefish_spawns': ['shallow_ocean', 'deep_ocean'],
        'mob_spawns/clam_spawns': ['shallow_ocean', 'shore'],
        'mob_spawns/coastal_crab_spawns': ['shallow_ocean', 'shore'],
        'mob_spawns/giant_clam_spawns': ['tropical', 'shallow_ocean'],
        'mob_spawns/hamster_spawns': ['temperate'],
        'mob_spawns/hamster_frequently_spawns': ['temperate'],
        'mob_spawns/herring_spawns': ['shallow_ocean', 'deep_ocean'],
        'mob_spawns/octopus_spawns': ['shallow_ocean', 'deep_ocean'],
        'mob_spawns/seahorse_spawns': ['tropical', 'shallow_ocean'],
        'mob_spawns/sea_cow_spawns': ['tropical', 'shallow_ocean'],
        'mob_spawns/sea_star_generates': ['shallow_ocean'],
        'mob_spawns/sea_urchin_generates': ['shallow_ocean'],
        'mob_spawns/snail_spawns': ['temperate'],
        'mob_spawns/sunfish_spawns': ['deep_ocean'],
        'mob_spawns/tuna_spawns': ['deep_ocean'],
        'small_anthill_generates': ['arid', 'temperate'],
        'has_flies': ['temperate', 'tropical', 'wetland'],
        'is_saltwater': ['oceanic', 'shore'],
        'is_island': ['shallow_ocean', 'shore'],
        'is_warm_ocean': ['shallow_ocean'],
        'is_cold_ocean': ['cold_ocean'],
        'is_lukewarm_ocean': ['shallow_ocean'],
        'lighter_inland_water': ['river_lake', 'wetland'],
        'dodo_island_generates': ['deep_ocean'],
        'deep_warm_island_generates': ['deep_ocean', 'tropical'],
        'variant_spawns/base_cold_spawns': ['cold'],
        'variant_spawns/base_warm_spawns': ['tropical', 'arid'],
        'variant_spawns/coastal_crab_cold_spawns': ['cold_ocean', 'shore'],
        'variant_spawns/coastal_crab_lukewarm_spawns': ['shallow_ocean', 'shore'],
        'variant_spawns/colorful_seahorses_spawn': ['tropical', 'shallow_ocean'],
        'variant_spawns/seal_cold_spawns': ['cold_ocean'],
        'variant_spawns/sea_life_deco_base_spawns': ['oceanic'],
    },
}

# biome modifier -> region group (hardcoded vanilla biome ids)
MODIFIER_BIOMES = {
    'ecologics': {
        'add_beach_features': 'shore',
        'add_green_maple_tree': 'temperate',
        'add_maple_tree_bees': 'temperate',
        'add_orange_maple_tree': 'temperate',
        'add_red_maple_tree': 'temperate',
        'add_yellow_maple_tree': 'temperate',
        'add_prickly_pear': 'arid',
        'add_walnut_tree': 'temperate',
        'add_thin_ice_patch': 'cold_ocean',
        'spawn_penguin': 'cold_ocean',
        'spawn_squirrel': 'temperate',
    },
    'farmersdelight': {
        'brown_mushroom_colony': 'temperate',
        'red_mushroom_colony': 'temperate',
        'wild_beetroots': 'temperate',
        'wild_cabbages': 'shore',
        'wild_carrots': 'temperate',
        'wild_onions': 'temperate',
        'wild_potatoes': 'temperate',
        'wild_rice': 'wetland',
        'wild_tomatoes': 'tropical',
    },
    'create': {
        'zinc_ore': 'all_tfc',
        'striated_ores_overworld': 'all_tfc',
    },
    'spawn': {
        'add_item_in_a_bottle_beach': 'shore',
        'add_item_in_a_bottle_ocean': 'oceanic',
        'add_reefstone': 'shallow_ocean',
        'stranded_spawns': 'shore',
        'add_windswept_grass': 'shore',
        'add_zombified_flower': 'tropical',
        'add_seal': 'cold_ocean',
        'add_spider_crab': 'cold_ocean',
        'add_barbed': 'shallow_ocean',
        'add_dead_sea_star': 'shore',
        'add_dead_sea_urchin': 'shore',
        'add_dragon_reeds_mangrove_swamp': 'wetland',
        'add_dragon_reeds_river': 'wetland',
        'add_dragon_reeds_swamp': 'wetland',
        'add_flukeshroom': 'temperate',
    },
    'locks': {
        'add_steel_ore': 'all_tfc',
    },
}

DISABLED_MODIFIERS = {
    'ecologics': ['spawn_camel'],
}

VANILLA_ANIMALS = [
    'minecraft:allay', 'minecraft:axolotl', 'minecraft:bat', 'minecraft:bee',
    'minecraft:camel', 'minecraft:cat', 'minecraft:chicken', 'minecraft:cod',
    'minecraft:cow', 'minecraft:dolphin', 'minecraft:donkey', 'minecraft:fox',
    'minecraft:frog', 'minecraft:glow_squid', 'minecraft:goat', 'minecraft:horse',
    'minecraft:llama', 'minecraft:mule', 'minecraft:ocelot', 'minecraft:panda',
    'minecraft:parrot', 'minecraft:pig', 'minecraft:polar_bear', 'minecraft:pufferfish',
    'minecraft:rabbit', 'minecraft:salmon', 'minecraft:sheep', 'minecraft:squid',
    'minecraft:strider', 'minecraft:tadpole', 'minecraft:trader_llama',
    'minecraft:tropical_fish', 'minecraft:turtle', 'minecraft:wolf',
]


_JARS = {}


def find_jar(modid):
    """Locate the jar that owns data/<modid>/ (compat jars only declare the modId)."""
    if modid in _JARS:
        return _JARS[modid]
    candidates = []
    for name in sorted(os.listdir(MODS)):
        if not name.endswith('.jar'):
            continue
        path = os.path.join(MODS, name)
        try:
            with zipfile.ZipFile(path) as z:
                names = z.namelist()
                toml = z.read('META-INF/neoforge.mods.toml') \
                    if 'META-INF/neoforge.mods.toml' in names else b''
        except zipfile.BadZipFile:
            continue
        if not re.search(r'modId\s*=\s*"%s"' % re.escape(modid),
                         toml.decode('utf-8', 'replace')):
            continue
        owns_data = any(n.startswith('data/%s/' % modid) for n in names)
        candidates.append((not owns_data, not name.lower().startswith(modid.lower()),
                           path))
    if not candidates:
        raise SystemExit('jar not found for ' + modid)
    path = min(candidates)[2]
    _JARS[modid] = path
    return path


def existing_tag_path(modid, tag):
    """Return the full jar path of a mod tag, if the mod ships one."""
    jar = find_jar(modid)
    with zipfile.ZipFile(jar) as z:
        path = 'data/%s/tags/worldgen/biome/%s.json' % (modid, tag)
        if path not in z.namelist():
            return None
        return json.loads(z.read(path))


def main():
    groups = build_groups()
    for name, values in groups.items():
        write_json(os.path.join(DATA, 'empirecraft', 'tags', 'worldgen', 'biome',
                                name + '.json'), {'values': values})

    for modid, tags in TAG_OVERRIDES.items():
        for tag, group_names in tags.items():
            original = existing_tag_path(modid, tag)
            if original is None:
                raise SystemExit('missing mod tag %s:%s' % (modid, tag))
            write_json(os.path.join(DATA, modid, 'tags', 'worldgen', 'biome',
                                    tag + '.json'), {
                'replace': True,
                'values': ['#empirecraft:' + g for g in group_names],
            })

    for modid, modifiers in MODIFIER_BIOMES.items():
        jar = find_jar(modid)
        with zipfile.ZipFile(jar) as z:
            for name, group in modifiers.items():
                path = 'data/%s/neoforge/biome_modifier/%s.json' % (modid, name)
                if path not in z.namelist():
                    raise SystemExit('missing modifier ' + path)
                data = json.loads(z.read(path))
                data.pop('denied_biomes', None)
                if 'allowed_biomes' in data:
                    data['allowed_biomes'] = '#empirecraft:' + group
                elif 'biomes' in data:
                    data['biomes'] = '#empirecraft:' + group
                else:
                    raise SystemExit('modifier without biomes field: ' + path)
                write_json(os.path.join(DATA, modid, 'neoforge', 'biome_modifier',
                                        name + '.json'), data)

    for modid, names in DISABLED_MODIFIERS.items():
        for name in names:
            write_json(os.path.join(DATA, modid, 'neoforge', 'biome_modifier',
                                    name + '.json'), {'type': 'neoforge:none'})

    write_json(os.path.join(DATA, 'empirecraft', 'neoforge', 'biome_modifier',
                            'remove_vanilla_animals.json'), {
        'type': 'neoforge:remove_spawns',
        'biomes': '#empirecraft:all_tfc',
        'entity_types': VANILLA_ANIMALS,
    })
    print('regions:', {k: len(v) for k, v in sorted(groups.items())})


if __name__ == '__main__':
    main()
