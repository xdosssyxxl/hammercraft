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
    public static final DeferredRegister<CreativeModeTab> TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, Hammercraft.ID);

    public static final RegistryObject<Block> WARP_BEACON = BLOCKS.register("warp_beacon",
            () -> new WarpBeaconBlock(BlockBehaviour.Properties.copy(Blocks.IRON_BLOCK)
                    .requiresCorrectToolForDrops().lightLevel(s -> 10)));

    public static final RegistryObject<EntityType<OrkEntity>> ORK = ENTITIES.register("ork",
            () -> EntityType.Builder.of(OrkEntity::new, MobCategory.MONSTER).sized(0.7F, 2.0F).build("ork"));

    public static final RegistryObject<EntityType<OrkEntity>> FROST_WALKER = mob("frost_walker");
    public static final RegistryObject<EntityType<OrkEntity>> RUST_AUTOMATON = mob("rust_automaton");
    public static final RegistryObject<EntityType<OrkEntity>> SPORE_HUNTER = mob("spore_hunter");

    private static RegistryObject<EntityType<OrkEntity>> mob(String id) {
        return ENTITIES.register(id, () -> EntityType.Builder.of(OrkEntity::new, MobCategory.MONSTER).sized(0.7F, 2.0F).build(id));
    }

    static {
        ITEMS.register("warp_beacon", () -> new BlockItem(WARP_BEACON.get(), new Item.Properties()));
        for (Legion legion : Legion.values()) {
            for (ArmorItem.Type type : ArmorItem.Type.values()) {
                ITEMS.register(legion.id + "_" + type.getName(),
                        () -> new ArmorItem(legion, type, new Item.Properties()));
            }
        }
        ITEMS.register("frost_walker_spawn_egg", () -> new ForgeSpawnEggItem(FROST_WALKER, 0xAFD7EB, 0x3C5A82, new Item.Properties()));
        ITEMS.register("rust_automaton_spawn_egg", () -> new ForgeSpawnEggItem(RUST_AUTOMATON, 0x965A32, 0x504B46, new Item.Properties()));
        ITEMS.register("spore_hunter_spawn_egg", () -> new ForgeSpawnEggItem(SPORE_HUNTER, 0x6E4682, 0x28502D, new Item.Properties()));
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
    public static final RegistryObject<Item> CERAMITE = ITEMS.register("ceramite", () -> new Item(new Item.Properties()));
    public static final RegistryObject<Item> WARP_CELL = ITEMS.register("warp_cell", () -> new Item(new Item.Properties().stacksTo(16)));
    public static final RegistryObject<Item> BOLT = ITEMS.register("bolt", () -> new Item(new Item.Properties()));
    public static final RegistryObject<Item> BOLTER = ITEMS.register("bolter", () -> new BolterItem(new Item.Properties().durability(600)));
    public static final RegistryObject<Item> CHAINSWORD = ITEMS.register("chainsword",
            () -> new SwordItem(Tiers.DIAMOND, 4, -2.2F, new Item.Properties()));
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
