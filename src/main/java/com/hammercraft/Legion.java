package com.hammercraft;

import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ArmorMaterial;
import net.minecraft.world.item.crafting.Ingredient;

public enum Legion implements ArmorMaterial {
    AMBER_GUARD("amber_guard"),
    JADE_SPEARS("jade_spears"),
    ASH_OWLS("ash_owls"),
    TIDE_WATCH("tide_watch"),
    DAWN_HERONS("dawn_herons"),
    MOSS_SERPENTS("moss_serpents");

    public final String id;

    Legion(String id) { this.id = id; }

    @Override public int getDurabilityForType(ArmorItem.Type type) {
        return switch (type) { case HELMET -> 440; case CHESTPLATE -> 640; case LEGGINGS -> 600; case BOOTS -> 520; };
    }
    @Override public int getDefenseForType(ArmorItem.Type type) {
        return switch (type) { case HELMET -> 3; case CHESTPLATE -> 8; case LEGGINGS -> 6; case BOOTS -> 3; };
    }
    @Override public int getEnchantmentValue() { return 10; }
    @Override public SoundEvent getEquipSound() { return SoundEvents.ARMOR_EQUIP_NETHERITE; }
    @Override public Ingredient getRepairIngredient() { return Ingredient.of(ModContent.CERAMITE.get()); }
    @Override public String getName() { return Hammercraft.ID + ":" + id; }
    @Override public float getToughness() { return 2.0F; }
    @Override public float getKnockbackResistance() { return 0.1F; }
}
