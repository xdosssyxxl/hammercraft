package com.hammercraft;

import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;

/** Планеты системы «Предел». */
public enum Planet {
    TERRA("terra", Level.OVERWORLD),
    KHARR("kharr", own("kharr")),
    HELDA("helda", own("helda")),
    TARR("tarr", own("tarr")),
    SILVANA("silvana", own("silvana")),
    VORUN("vorun", own("vorun")),
    OSSA("ossa", own("ossa")),
    NEREA("nerea", own("nerea"));

    public final String id;
    public final ResourceKey<Level> key;

    Planet(String id, ResourceKey<Level> key) {
        this.id = id;
        this.key = key;
    }

    private static ResourceKey<Level> own(String id) {
        return ResourceKey.create(Registries.DIMENSION, new ResourceLocation(Hammercraft.ID, id));
    }

    /** Местный враг планеты или null для родного мира. */
    public EntityType<OrkEntity> mob() {
        return switch (this) {
            case TERRA -> null;
            case KHARR -> ModContent.ORK.get();
            case HELDA -> ModContent.FROST_WALKER.get();
            case TARR -> ModContent.RUST_AUTOMATON.get();
            case SILVANA -> ModContent.SPORE_HUNTER.get();
            case VORUN -> ModContent.ASH_BORN.get();
            case OSSA -> ModContent.BONE_RAIDER.get();
            case NEREA -> ModContent.TIDE_STALKER.get();
        };
    }

    /** Блок-акцент для построек (шипы, кристаллы, остовы). */
    public String accent() {
        return switch (this) {
            case HELDA -> "helda_crystal"; case TARR -> "tarr_wreck"; case SILVANA -> "silvana_trunk";
            case VORUN -> "vorun_spike"; case OSSA -> "ossa_spike"; case NEREA -> "nerea_coral"; default -> "kharr_spike";
        };
    }

    public Component title() { return Component.translatable("planet.hammercraft." + id); }
}
