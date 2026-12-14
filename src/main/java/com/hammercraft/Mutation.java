package com.hammercraft;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;

import java.util.UUID;

/** Стадия: 0 человек, 1-2 неофит, 3 Астартес, 4 Примарх. Сохраняется после смерти. */
public class Mutation {
    private static final UUID HEALTH = UUID.fromString("6f1b0c1e-0001-4a5e-9a10-000000000001");
    private static final UUID DAMAGE = UUID.fromString("6f1b0c1e-0001-4a5e-9a10-000000000002");
    private static final UUID SPEED = UUID.fromString("6f1b0c1e-0001-4a5e-9a10-000000000003");
    private static final UUID ARMOR = UUID.fromString("6f1b0c1e-0001-4a5e-9a10-000000000004");

    private static CompoundTag data(Player p) {
        CompoundTag root = p.getPersistentData();
        if (!root.contains(Player.PERSISTED_NBT_TAG)) root.put(Player.PERSISTED_NBT_TAG, new CompoundTag());
        return root.getCompound(Player.PERSISTED_NBT_TAG);
    }

    public static int stage(Player p) { return data(p).getInt("hcStage"); }
    public static int flaws(Player p) { return data(p).getInt("hcFlaws"); }

    public static void set(Player p, int stage, int flaws) {
        data(p).putInt("hcStage", stage);
        data(p).putInt("hcFlaws", flaws);
        apply(p);
    }

    public static void apply(Player p) {
        int s = stage(p);
        modify(p, Attributes.MAX_HEALTH, HEALTH, s * 5.0 - flaws(p) * 4.0, AttributeModifier.Operation.ADDITION);
        modify(p, Attributes.ATTACK_DAMAGE, DAMAGE, s * 1.5, AttributeModifier.Operation.ADDITION);
        modify(p, Attributes.MOVEMENT_SPEED, SPEED, s * 0.05, AttributeModifier.Operation.MULTIPLY_TOTAL);
        modify(p, Attributes.ARMOR, ARMOR, s, AttributeModifier.Operation.ADDITION);
        if (p.getHealth() > p.getMaxHealth()) p.setHealth(p.getMaxHealth());
    }

    private static void modify(Player p, Attribute attr, UUID id, double value, AttributeModifier.Operation op) {
        AttributeInstance inst = p.getAttribute(attr);
        if (inst == null) return;
        inst.removeModifier(id);
        if (value != 0) inst.addPermanentModifier(new AttributeModifier(id, "hammercraft", value, op));
    }
}
