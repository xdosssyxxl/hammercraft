import sys, os, json, re
sys.path.insert(0, os.path.dirname(__file__))
from planets import PLANETS, block_rows
RES = 'src/main/resources/'; A = RES+'assets/hammercraft/'; D = RES+'data/hammercraft/'; J = 'src/main/java/com/hammercraft/'
def put(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(s if isinstance(s, str) else json.dumps(s, ensure_ascii=False, indent=1))
lang = json.load(open(A+'lang/ru_ru.json', encoding='utf-8'))

# ---------- блоки ----------
rows = []; soft = []; stone = []; wood = []
for p in PLANETS:
    for (bid, ru, kind, ca, cb, light, hard, drop, fam) in block_rows(p):
        rows.append((bid, light, hard, fam)); lang[f'block.hammercraft.{bid}'] = ru
        put(A+f'models/block/{bid}.json', {"parent": "minecraft:block/cube_all", "textures": {"all": f"hammercraft:block/{bid}"}})
        put(A+f'blockstates/{bid}.json', {"variants": {"": {"model": f"hammercraft:block/{bid}"}}})
        put(A+f'models/item/{bid}.json', {"parent": f"hammercraft:block/{bid}"})
        e = {"type": "minecraft:item", "name": f"hammercraft:{drop or bid}"}
        if drop: e["functions"] = [{"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": 1, "max": 3}}]
        put(D+f'loot_tables/blocks/{bid}.json', {"type": "minecraft:block", "pools": [{"rolls": 1, "entries": [e], "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
        (soft if fam == 'soft' else wood if fam == 'wood' else stone).append('hammercraft:'+bid)
    lang[f'planet.hammercraft.{p["id"]}'] = f'{p["ru"]} — {p["sub"]}'
    lang[f'entity.hammercraft.{p["mob"]}'] = p['mob_ru']
    lang[f'item.hammercraft.{p["mob"]}_spawn_egg'] = f'Яйцо призыва: {p["mob_ru"].lower()}'
    put(A+f'models/item/{p["mob"]}_spawn_egg.json', {"parent": "minecraft:item/template_spawn_egg"})
T = RES+'data/minecraft/tags/blocks/mineable/'
put(T+'pickaxe.json', {"replace": False, "values": ['hammercraft:warp_beacon']+stone})
put(T+'shovel.json', {"replace": False, "values": soft})
put(T+'axe.json', {"replace": False, "values": wood})
put(RES+'data/minecraft/tags/blocks/needs_iron_tool.json', {"replace": False, "values": ['hammercraft:warp_beacon']})
for k, v in {'ember_core': 'Ядро жара', 'bone_relic': 'Костяная реликвия', 'tide_pearl': 'Приливная жемчужина'}.items():
    lang[f'item.hammercraft.{k}'] = v
    put(A+f'models/item/{k}.json', {"parent": "minecraft:item/generated", "textures": {"layer0": f"hammercraft:item/{k}"}})
lang['name.hammercraft.chief'] = 'Вождь аванпоста'
put(A+'lang/ru_ru.json', lang)

# ---------- Java: массив блоков и новые сущности ----------
s = open(J+'ModContent.java', encoding='utf-8').read()
arr = ',\n'.join(f'            {{"{b}", "{l}", "{h}", "{f}"}}' for b, l, h, f in rows)
s = re.sub(r'private static final String\[\]\[\] PLANET_BLOCKS = \{.*?\n    \};', 'private static final String[][] PLANET_BLOCKS = {\n'+arr+'\n    };', s, flags=re.S)
s = re.sub(r'Block base = def\[0\][^\n]*\n', 'Block base = def[3].equals("soft") ? Blocks.DIRT : def[3].equals("wood") ? Blocks.OAK_PLANKS : Blocks.STONE;\n            ', s)
if 'ASH_BORN' not in s:
    s = s.replace('    public static final RegistryObject<EntityType<OrkEntity>> SPORE_HUNTER = mob("spore_hunter");',
        '    public static final RegistryObject<EntityType<OrkEntity>> SPORE_HUNTER = mob("spore_hunter");\n'
        '    public static final RegistryObject<EntityType<OrkEntity>> ASH_BORN = mob("ash_born");\n'
        '    public static final RegistryObject<EntityType<OrkEntity>> BONE_RAIDER = mob("bone_raider");\n'
        '    public static final RegistryObject<EntityType<OrkEntity>> TIDE_STALKER = mob("tide_stalker");')
    s = s.replace('        ITEMS.register("ork_spawn_egg"',
        '        ITEMS.register("ash_born_spawn_egg", () -> new ForgeSpawnEggItem(ASH_BORN, 0x2A2428, 0xFF7A1E, new Item.Properties()));\n'
        '        ITEMS.register("bone_raider_spawn_egg", () -> new ForgeSpawnEggItem(BONE_RAIDER, 0xE0D8B8, 0x6A5E40, new Item.Properties()));\n'
        '        ITEMS.register("tide_stalker_spawn_egg", () -> new ForgeSpawnEggItem(TIDE_STALKER, 0x2E9EC8, 0x1A5A4A, new Item.Properties()));\n'
        '        ITEMS.register("ork_spawn_egg"')
    s = s.replace('    public static final RegistryObject<Item> CERAMITE =',
        '    public static final RegistryObject<Item> EMBER_CORE = ITEMS.register("ember_core", () -> new Item(new Item.Properties()));\n'
        '    public static final RegistryObject<Item> BONE_RELIC = ITEMS.register("bone_relic", () -> new Item(new Item.Properties()));\n'
        '    public static final RegistryObject<Item> TIDE_PEARL = ITEMS.register("tide_pearl", () -> new Item(new Item.Properties()));\n'
        '    public static final RegistryObject<Item> CERAMITE =')
    s = s.replace('        return ENTITIES.register(id, () -> EntityType.Builder.of(OrkEntity::new, MobCategory.MONSTER).sized(0.7F, 2.0F).build(id));',
        '        return ENTITIES.register(id, () -> {\n            EntityType.Builder<OrkEntity> b = EntityType.Builder.of(OrkEntity::new, MobCategory.MONSTER).sized(0.7F, 2.0F);\n'
        '            if (id.equals("ash_born")) b.fireImmune();\n            return b.build(id);\n        });')
    s = s.replace('    public static final RegistryObject<CreativeModeTab> TAB', '    public static final RegistryObject<CreativeModeTab> TAB')
open(J+'ModContent.java', 'w', encoding='utf-8').write(s)
assert 'fireImmune' in s and 'ASH_BORN' in s

# ---------- рецепты, добыча мобов, сундуки ----------
def shaped(name, result, pat, key, n):
    put(D+f'recipes/{name}.json', {"type": "minecraft:crafting_shaped", "pattern": pat,
        "key": {k: {"item": v if ':' in v else 'hammercraft:'+v} for k, v in key.items()}, "result": {"item": "hammercraft:"+result, "count": n}})
shaped('warp_cell_from_ember', 'warp_cell', [' R ', 'RER', ' R '], {'R': 'minecraft:redstone', 'E': 'ember_core'}, 4)
shaped('ceramite_from_relic', 'ceramite', ['ICI', 'CBC', 'ICI'], {'I': 'minecraft:iron_ingot', 'C': 'minecraft:clay_ball', 'B': 'bone_relic'}, 8)
shaped('stim_from_pearl', 'stim', ['P', 'S', 'B'], {'P': 'tide_pearl', 'S': 'minecraft:sugar', 'B': 'minecraft:glass_bottle'}, 2)
def entry(i, lo, hi, w=1):
    return {"type": "minecraft:item", "name": i if ':' in i else 'hammercraft:'+i, "weight": w,
            "functions": [{"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": lo, "max": hi}}]}
for p in PLANETS:
    put(D+f'loot_tables/entities/{p["mob"]}.json', {"type": "minecraft:entity", "pools": [{"rolls": 1, "entries": [entry(p['res'], 0, 2)]}]})
    common = [entry('ceramite', 1, 3, 4), entry('bolt', 4, 10, 4), entry('minecraft:iron_ingot', 1, 4, 4), entry('stim', 1, 1, 1), entry('warp_cell', 1, 1, 1)]
    put(D+f'loot_tables/chests/outpost_minor_{p["id"]}.json', {"type": "minecraft:chest", "pools": [{"rolls": 1, "entries": [entry(p['res'], 2, 5)]}, {"rolls": 2, "entries": common}]})
    rich = [entry('ceramite', 2, 6, 4), entry('bolt', 8, 16, 4), entry('warp_cell', 1, 3, 3), entry('minecraft:iron_ingot', 2, 6, 4),
            entry('minecraft:diamond', 1, 3, 2), entry('stim', 1, 2, 2), entry('gene_seed_1', 1, 1, 1)]
    put(D+f'loot_tables/chests/outpost_{p["id"]}.json', {"type": "minecraft:chest", "pools": [{"rolls": 2, "entries": [entry(p['res'], 6, 12)]}, {"rolls": 8, "entries": rich}]})
    put(D+f'loot_tables/chests/ruin_{p["id"]}.json', {"type": "minecraft:chest", "pools": [{"rolls": 1, "entries": [entry(p['res'], 1, 4)]}, {"rolls": 3, "entries": common+[entry('minecraft:gold_ingot', 1, 3, 2)]}]})

# ---------- мир ----------
def blk(n, **props):
    r = {"Name": n}
    if props: r["Properties"] = props
    return {"type": "minecraft:block", "result_state": r}
def cond(c, t): return {"type": "minecraft:condition", "if_true": c, "then_run": t}
def seq(*r): return {"type": "minecraft:sequence", "sequence": list(r)}
def depth(add): return {"type": "minecraft:stone_depth", "offset": 0, "add_surface_depth": add, "secondary_depth_range": 0, "surface_type": "floor"}
def biome_is(*b): return {"type": "minecraft:biome", "biome_is": [f'hammercraft:{x}' for x in b]}
def grad(a, b, fa, fb): return {"type": "minecraft:y_clamped_gradient", "from_y": a, "to_y": b, "from_value": fa, "to_value": fb}
def add(a, b): return {"type": "minecraft:add", "argument1": a, "argument2": b}
def mul(a, b): return {"type": "minecraft:mul", "argument1": a, "argument2": b}
def shifted(noise): return {"type": "minecraft:flat_cache", "argument": {"type": "minecraft:shifted_noise", "noise": noise, "xz_scale": 0.25, "y_scale": 0.0,
                            "shift_x": "minecraft:shift_x", "shift_y": 0.0, "shift_z": "minecraft:shift_z"}}
slide = add(0.1171875, mul(grad(-64, -40, 0.0, 1.0), add(-0.1171875, add(-0.078125, mul(grad(240, 256, 1.0, 0.0), add(0.078125, "minecraft:overworld/sloped_cheese"))))))
FINAL = {"type": "minecraft:squeeze", "argument": mul(0.64, {"type": "minecraft:interpolated", "argument": {"type": "minecraft:blend_density", "argument": slide}})}

def tree_conf(p):
    pid = p['id']; log, cn = p['log'][0], p['canopy'][0]
    trunk = lambda kind, b, ra, rb: {"type": f"minecraft:{kind}", "base_height": b, "height_rand_a": ra, "height_rand_b": rb}
    size = {"type": "minecraft:two_layers_feature_size", "limit": 1, "lower_size": 0, "upper_size": 1}
    t = p['tree']
    if t == 'thorn': tp, fp = trunk('straight_trunk_placer', 3, 2, 1), {"type": "minecraft:blob_foliage_placer", "radius": 2, "offset": 0, "height": 2}
    elif t == 'spruce': tp, fp = trunk('straight_trunk_placer', 5, 2, 1), {"type": "minecraft:spruce_foliage_placer", "radius": {"type": "minecraft:uniform", "value": {"min_inclusive": 2, "max_inclusive": 3}}, "offset": {"type": "minecraft:uniform", "value": {"min_inclusive": 0, "max_inclusive": 2}}, "trunk_height": {"type": "minecraft:uniform", "value": {"min_inclusive": 1, "max_inclusive": 2}}}
    elif t == 'acacia': tp, fp = trunk('forking_trunk_placer', 4, 2, 2), {"type": "minecraft:acacia_foliage_placer", "radius": 2, "offset": 0}
    elif t == 'fork': tp, fp = trunk('forking_trunk_placer', 3, 2, 1), {"type": "minecraft:blob_foliage_placer", "radius": 2, "offset": 0, "height": 2}
    elif t == 'bush': tp, fp = trunk('straight_trunk_placer', 3, 1, 1), {"type": "minecraft:bush_foliage_placer", "radius": 2, "offset": 1, "height": 2}
    elif t == 'blob': tp, fp = trunk('straight_trunk_placer', 4, 2, 1), {"type": "minecraft:blob_foliage_placer", "radius": 3, "offset": 0, "height": 3}
    else: tp, fp = trunk('straight_trunk_placer', 6, 3, 2), {"type": "minecraft:blob_foliage_placer", "radius": 3, "offset": 0, "height": 2}
    st = lambda n: {"type": "minecraft:simple_state_provider", "state": {"Name": f"hammercraft:{n}"}}
    return {"type": "minecraft:tree", "config": {"ignore_vines": True, "force_dirt": False, "decorators": [], "dirt_provider": st(f'{pid}_soil'),
            "trunk_provider": st(log), "foliage_provider": st(cn), "trunk_placer": tp, "foliage_placer": fp, "minimum_size": size}}

def build_planet(p):
    pid = p['id']; g = f'hammercraft:{pid}_ground'
    ground_filter = {"type": "minecraft:block_predicate_filter", "predicate": {"type": "minecraft:matching_blocks", "blocks": g, "offset": [0, -1, 0]}}
    surf = [{"type": "minecraft:in_square"}, {"type": "minecraft:heightmap", "heightmap": "WORLD_SURFACE_WG"}, ground_filter, {"type": "minecraft:biome"}]
    def feature(name, conf, placement):
        put(D+f'worldgen/configured_feature/{name}.json', conf); put(D+f'worldgen/placed_feature/{name}.json', {"feature": f"hammercraft:{name}", "placement": placement})
        return f'hammercraft:{name}'
    ore = feature(p['ore'][0], {"type": "minecraft:ore", "config": {"size": 8, "discard_chance_on_air_exposure": 0.0,
        "targets": [{"target": {"predicate_type": "minecraft:block_match", "block": f"hammercraft:{pid}_rock"}, "state": {"Name": f"hammercraft:{p['ore'][0]}"}}]}},
        [{"type": "minecraft:count", "count": 16}, {"type": "minecraft:in_square"},
         {"type": "minecraft:height_range", "height": {"type": "minecraft:uniform", "min_inclusive": {"absolute": -20}, "max_inclusive": {"absolute": 120}}}, {"type": "minecraft:biome"}])
    tconf = tree_conf(p)
    forest = feature(f'{pid}_trees_forest', tconf, [{"type": "minecraft:count", "count": 7}]+surf)
    sparse = feature(f'{pid}_trees_sparse', tconf, [{"type": "minecraft:rarity_filter", "chance": 3}]+surf)
    d = p['deco']
    deco = feature(f'{pid}_deco', {"type": "minecraft:block_column", "config": {"direction": "up", "prioritize_tip": False,
        "allowed_placement": {"type": "minecraft:matching_blocks", "blocks": "minecraft:air"},
        "layers": [{"height": {"type": "minecraft:uniform", "value": {"min_inclusive": 1 if d[0] == 'silvana_stump' else 2, "max_inclusive": 2 if d[0] == 'silvana_stump' else 7}},
                    "provider": {"type": "minecraft:simple_state_provider", "state": {"Name": f"hammercraft:{d[0]}"}}}]}},
        [{"type": "minecraft:rarity_filter", "chance": 2}]+surf)
    ruin = 'hammercraft:ruin'
    def biome(kind, feats):
        fl = [[] for _ in range(11)]; fl[6] = [ore]; fl[9] = feats
        water = p['water']
        put(D+f'worldgen/biome/{pid}_{kind}.json', {"has_precipitation": p['snow'], "temperature": -0.5 if p['snow'] else 0.8, "downfall": 0.4 if p['snow'] else 0.0,
            "effects": {"sky_color": p['sky'], "fog_color": p['fog'], "water_color": water, "water_fog_color": water & 0x7F7F7F},
            "spawners": {}, "spawn_costs": {}, "carvers": {}, "features": fl})
    biome('plains', [sparse, deco, ruin]); biome('forest', [forest, ruin]); biome('mountains', [deco]); biome('river', []); biome('ocean', []); biome('shore', [])
    # распределение биомов по климату
    def P(h, c, e, w): return {"temperature": [-1, 1], "humidity": h, "continentalness": c, "erosion": e, "weirdness": w, "depth": 0.0, "offset": 0.0}
    both = [[-1, -0.05], [0.05, 1]]; inland = [-0.11, 1]; biomes = []
    biomes.append({"biome": f"hammercraft:{pid}_ocean", "parameters": P([-1, 1], [-1, -0.19], [-1, 1], [-1, 1])})
    biomes.append({"biome": f"hammercraft:{pid}_shore", "parameters": P([-1, 1], [-0.19, -0.11], [-1, 1], [-1, 1])})
    biomes.append({"biome": f"hammercraft:{pid}_river", "parameters": P([-1, 1], inland, [-1, 1], [-0.05, 0.05])})
    for w in both:
        biomes.append({"biome": f"hammercraft:{pid}_mountains", "parameters": P([-1, 1], inland, [-1, p["mtn"]], w)})
        biomes.append({"biome": f"hammercraft:{pid}_forest", "parameters": P([p["forest"], 1], inland, [p["mtn"], 1], w)})
        biomes.append({"biome": f"hammercraft:{pid}_plains", "parameters": P([-1, p["forest"]], inland, [p["mtn"], 1], w)})
    put(D+f'dimension/{pid}.json', {"type": "hammercraft:kharr", "generator": {"type": "minecraft:noise", "settings": f"hammercraft:{pid}",
        "biome_source": {"type": "minecraft:multi_noise", "biomes": biomes}}})
    # поверхность
    ground, soil, rock = f'hammercraft:{pid}_ground', f'hammercraft:{pid}_soil', f'hammercraft:{pid}_rock'
    cap = [cond({"type": "minecraft:y_above", "anchor": {"absolute": 110}, "surface_depth_multiplier": 0, "add_stone_depth": False}, cond(depth(False), blk(ground)))] if p['snow'] else []
    rule = seq(cond({"type": "minecraft:vertical_gradient", "random_name": "minecraft:bedrock_floor", "true_at_and_below": {"above_bottom": 0}, "false_at_and_above": {"above_bottom": 5}}, blk('minecraft:bedrock')),
        cond({"type": "minecraft:above_preliminary_surface"}, seq(
            cond(biome_is(f'{pid}_mountains'), seq(*cap, cond(depth(True), blk(rock)))),
            cond(biome_is(f'{pid}_shore', f'{pid}_river', f'{pid}_ocean'), cond(depth(True), blk(soil))),
            cond(depth(False), cond({"type": "minecraft:water", "offset": -1, "surface_depth_multiplier": 0, "add_stone_depth": False}, blk(ground))),
            cond(depth(True), blk(soil)))))
    router = {"barrier": 0.0, "fluid_level_floodedness": 0.0, "fluid_level_spread": 0.0, "lava": 0.0,
              "temperature": shifted('minecraft:temperature'), "vegetation": shifted('minecraft:vegetation'),
              "continents": "minecraft:overworld/continents", "erosion": "minecraft:overworld/erosion", "depth": "minecraft:overworld/depth", "ridges": "minecraft:overworld/ridges",
              "initial_density_without_jaggedness": slide, "final_density": FINAL, "vein_toggle": 0.0, "vein_ridged": 0.0, "vein_gap": 0.0}
    fluid = {"Name": p['fluid'], "Properties": {"level": "0"}}
    put(D+f'worldgen/noise_settings/{pid}.json', {"sea_level": p['sea'], "disable_mob_generation": False, "aquifers_enabled": False, "ore_veins_enabled": False,
        "legacy_random_source": False, "default_block": {"Name": rock}, "default_fluid": fluid,
        "noise": {"min_y": -64, "height": 384, "size_horizontal": 1, "size_vertical": 2}, "noise_router": router, "spawn_target": [], "surface_rule": rule})

for fn in os.listdir(D+'worldgen/biome') if os.path.isdir(D+'worldgen/biome') else []: os.remove(D+'worldgen/biome/'+fn)
for sub in ('configured_feature', 'placed_feature'):
    pth = D+'worldgen/'+sub
    if os.path.isdir(pth):
        for fn in os.listdir(pth): os.remove(pth+'/'+fn)
for p in PLANETS: build_planet(p)
put(D+'worldgen/configured_feature/ruin.json', {"type": "hammercraft:ruin", "config": {}})
put(D+'worldgen/placed_feature/ruin.json', {"feature": "hammercraft:ruin", "placement": [{"type": "minecraft:rarity_filter", "chance": 14}, {"type": "minecraft:in_square"},
    {"type": "minecraft:heightmap", "heightmap": "WORLD_SURFACE_WG"}, {"type": "minecraft:biome"}]})
for old in ('worldgen/noise',):
    if os.path.isdir(D+old):
        for fn in os.listdir(D+old): os.remove(D+old+'/'+fn)
print('world ok', len(rows), 'blocks')
