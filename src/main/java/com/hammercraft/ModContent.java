package com.hammercraft;

import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.item.*;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraftforge.common.ForgeSpawnEggItem;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

public class ModContent {
    public static final DeferredRegister<Block> BLOCKS = DeferredRegister.create(ForgeRegistries.BLOCKS, Hammercraft.ID);
    public static final DeferredRegister<Item> ITEMS = DeferredRegister.create(ForgeRegistries.ITEMS, Hammercraft.ID);
    public static final DeferredRegister<EntityType<?>> ENTITIES = DeferredRegister.create(ForgeRegistries.ENTITY_TYPES, Hammercraft.ID);
    public static final DeferredRegister<net.minecraft.world.level.levelgen.feature.Feature<?>> FEATURES = DeferredRegister.create(ForgeRegistries.FEATURES, Hammercraft.ID);
    public static final RegistryObject<net.minecraft.world.level.levelgen.feature.Feature<?>> RUIN = FEATURES.register("ruin", RuinFeature::new);
    public static final DeferredRegister<CreativeModeTab> TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, Hammercraft.ID);

    public static final RegistryObject<Block> WARP_BEACON = BLOCKS.register("warp_beacon",
            () -> new WarpBeaconBlock(BlockBehaviour.Properties.copy(Blocks.IRON_BLOCK)
                    .requiresCorrectToolForDrops().lightLevel(s -> 10)));

    public static final RegistryObject<EntityType<OrkEntity>> ORK = ENTITIES.register("ork",
            () -> EntityType.Builder.of(OrkEntity::new, MobCategory.MONSTER).sized(0.7F, 2.0F).build("ork"));

    public static final RegistryObject<EntityType<OrkEntity>> FROST_WALKER = mob("frost_walker");
    public static final RegistryObject<EntityType<OrkEntity>> RUST_AUTOMATON = mob("rust_automaton");
    public static final RegistryObject<EntityType<OrkEntity>> SPORE_HUNTER = mob("spore_hunter");
    public static final RegistryObject<EntityType<OrkEntity>> ASH_BORN = mob("ash_born");
    public static final RegistryObject<EntityType<OrkEntity>> BONE_RAIDER = mob("bone_raider");
    public static final RegistryObject<EntityType<OrkEntity>> TIDE_STALKER = mob("tide_stalker");

    private static RegistryObject<EntityType<OrkEntity>> mob(String id) {
        return ENTITIES.register(id, () -> {
            EntityType.Builder<OrkEntity> b = EntityType.Builder.of(OrkEntity::new, MobCategory.MONSTER).sized(0.7F, 2.0F);
            if (id.equals("ash_born")) b.fireImmune();
            return b.build(id);
        });
    }

    private static final String[][] PLANET_BLOCKS = {
            {"kharr_ground", "0", "0.6", "soft"},
            {"kharr_soil", "0", "0.5", "soft"},
            {"kharr_rock", "0", "1.5", "stone"},
            {"kharr_brick", "0", "1.5", "stone"},
            {"scrap_ore", "4", "3.0", "stone"},
            {"kharr_spike", "0", "1.5", "stone"},
            {"kharr_thorn", "0", "0.5", "soft"},
            {"helda_ground", "0", "0.6", "soft"},
            {"helda_soil", "0", "0.5", "soft"},
            {"helda_rock", "0", "1.5", "stone"},
            {"helda_brick", "0", "1.5", "stone"},
            {"cryo_ore", "4", "3.0", "stone"},
            {"helda_crystal", "10", "1.5", "stone"},
            {"helda_frostwood", "0", "2.0", "wood"},
            {"helda_frostleaf", "0", "0.5", "soft"},
            {"tarr_ground", "0", "0.6", "soft"},
            {"tarr_soil", "0", "0.5", "soft"},
            {"tarr_rock", "0", "1.5", "stone"},
            {"tarr_brick", "0", "1.5", "stone"},
            {"mechanism_ore", "4", "3.0", "stone"},
            {"tarr_wreck", "0", "3.0", "stone"},
            {"tarr_rustweed", "0", "0.5", "soft"},
            {"silvana_ground", "0", "0.6", "soft"},
            {"silvana_soil", "0", "0.5", "soft"},
            {"silvana_rock", "0", "1.5", "stone"},
            {"silvana_brick", "0", "1.5", "stone"},
            {"amber_ore", "4", "3.0", "stone"},
            {"silvana_stump", "0", "1.5", "stone"},
            {"silvana_trunk", "0", "2.0", "wood"},
            {"silvana_cap", "0", "0.5", "soft"},
            {"vorun_ground", "0", "0.6", "soft"},
            {"vorun_soil", "0", "0.5", "soft"},
            {"vorun_rock", "0", "1.5", "stone"},
            {"vorun_brick", "0", "1.5", "stone"},
            {"ember_ore", "4", "3.0", "stone"},
            {"vorun_spike", "0", "1.5", "stone"},
            {"vorun_charwood", "0", "2.0", "wood"},
            {"vorun_cinder", "8", "0.5", "soft"},
            {"ossa_ground", "0", "0.6", "soft"},
            {"ossa_soil", "0", "0.5", "soft"},
            {"ossa_rock", "0", "1.5", "stone"},
            {"ossa_brick", "0", "1.5", "stone"},
            {"relic_ore", "4", "3.0", "stone"},
            {"ossa_spike", "0", "1.5", "stone"},
            {"ossa_bonewood", "0", "2.0", "wood"},
            {"ossa_shroud", "0", "0.5", "soft"},
            {"nerea_ground", "0", "0.6", "soft"},
            {"nerea_soil", "0", "0.5", "soft"},
            {"nerea_rock", "0", "1.5", "stone"},
            {"nerea_brick", "0", "1.5", "stone"},
            {"pearl_ore", "4", "3.0", "stone"},
            {"nerea_coral", "10", "1.5", "stone"},
            {"nerea_mangrove", "0", "2.0", "wood"},
            {"nerea_frond", "0", "0.5", "soft"}
    };

    static {
        for (String[] def : PLANET_BLOCKS) {
            int light = Integer.parseInt(def[1]);
            float hardness = Float.parseFloat(def[2]);
            Block base = def[3].equals("soft") ? Blocks.DIRT : def[3].equals("wood") ? Blocks.OAK_PLANKS : Blocks.STONE;
                        RegistryObject<Block> block = BLOCKS.register(def[0], () -> new Block(BlockBehaviour.Properties.copy(base)
                    .strength(hardness, 6.0F).lightLevel(s -> light)));
            ITEMS.register(def[0], () -> new BlockItem(block.get(), new Item.Properties()));
        }
        ITEMS.register("warp_beacon", () -> new BlockItem(WARP_BEACON.get(), new Item.Properties()));
        for (Legion legion : Legion.values()) {
            for (ArmorItem.Type type : ArmorItem.Type.values()) {
                ITEMS.register(legion.id + "_" + type.getName(),
                        () -> (type == ArmorItem.Type.HELMET || type == ArmorItem.Type.CHESTPLATE)
                                ? new PauldronArmorItem(legion, type, new Item.Properties())
                                : new ArmorItem(legion, type, new Item.Properties()));
            }
        }
        ITEMS.register("frost_walker_spawn_egg", () -> new ForgeSpawnEggItem(FROST_WALKER, 0xAFD7EB, 0x3C5A82, new Item.Properties()));
        ITEMS.register("rust_automaton_spawn_egg", () -> new ForgeSpawnEggItem(RUST_AUTOMATON, 0x965A32, 0x504B46, new Item.Properties()));
        ITEMS.register("spore_hunter_spawn_egg", () -> new ForgeSpawnEggItem(SPORE_HUNTER, 0x6E4682, 0x28502D, new Item.Properties()));
        ITEMS.register("ash_born_spawn_egg", () -> new ForgeSpawnEggItem(ASH_BORN, 0x2A2428, 0xFF7A1E, new Item.Properties()));
        ITEMS.register("bone_raider_spawn_egg", () -> new ForgeSpawnEggItem(BONE_RAIDER, 0xE0D8B8, 0x6A5E40, new Item.Properties()));
        ITEMS.register("tide_stalker_spawn_egg", () -> new ForgeSpawnEggItem(TIDE_STALKER, 0x2E9EC8, 0x1A5A4A, new Item.Properties()));
        ITEMS.register("ork_spawn_egg", () -> new ForgeSpawnEggItem(ORK, 0x4C8C2B, 0x3A2A1A, new Item.Properties()));
    }

    public static final RegistryObject<Item> SCRAP = ITEMS.register("scrap", () -> new Item(new Item.Properties()));
    public static final RegistryObject<Item> CRYO_CRYSTAL = ITEMS.register("cryo_crystal", () -> new Item(new Item.Properties()));
    public static final RegistryObject<Item> OLD_MECHANISM = ITEMS.register("old_mechanism", () -> new Item(new Item.Properties()));
    public static final RegistryObject<Item> SPORE_AMBER = ITEMS.register("spore_amber", () -> new Item(new Item.Properties()));
    public static final RegistryObject<Item> STIM = ITEMS.register("stim", () -> new Item(new Item.Properties().stacksTo(16)
            .food(new FoodProperties.Builder().alwaysEat()
                    .effect(() -> new MobEffectInstance(MobEffects.REGENERATION, 200, 1), 1.0F)
                    .effect(() -> new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 600), 1.0F).build())));
    public static final RegistryObject<Item> EMBER_CORE = ITEMS.register("ember_core", () -> new Item(new Item.Properties()));
    public static final RegistryObject<Item> BONE_RELIC = ITEMS.register("bone_relic", () -> new Item(new Item.Properties()));
    public static final RegistryObject<Item> TIDE_PEARL = ITEMS.register("tide_pearl", () -> new Item(new Item.Properties()));
    public static final RegistryObject<Item> CERAMITE = ITEMS.register("ceramite", () -> new Item(new Item.Properties()));
    public static final RegistryObject<Item> WARP_CELL = ITEMS.register("warp_cell", () -> new Item(new Item.Properties().stacksTo(16)));
    public static final RegistryObject<Item> BOLT = ITEMS.register("bolt", () -> new Item(new Item.Properties()));
    public static final RegistryObject<Item> BOLTER = ITEMS.register("bolter", () -> new BolterItem(new Item.Properties().durability(600)));
    public static final RegistryObject<Item> CHAINSWORD = ITEMS.register("chainsword",
            () -> new ChainswordItem(Tiers.DIAMOND, 4, -2.2F, new Item.Properties()));
    public static final RegistryObject<Item> GENE_SEED_1 = gene("gene_seed_1", 0, 95);
    public static final RegistryObject<Item> GENE_SEED_2 = gene("gene_seed_2", 1, 90);
    public static final RegistryObject<Item> GENE_SEED_3 = gene("gene_seed_3", 2, 85);
    public static final RegistryObject<Item> PRIMARCH_SAMPLE = gene("primarch_sample", 3, 60);

    private static RegistryObject<Item> gene(String id, int from, int chance) {
        return ITEMS.register(id, () -> new GeneSeedItem(from, chance, new Item.Properties().stacksTo(1)));
    }

    public static final RegistryObject<CreativeModeTab> TAB = TABS.register("main", () -> CreativeModeTab.builder()
            .title(Component.translatable("itemGroup.hammercraft"))
            .icon(() -> new ItemStack(CHAINSWORD.get()))
            .displayItems((params, out) -> ITEMS.getEntries().forEach(e -> out.accept(e.get())))
            .build());
}
