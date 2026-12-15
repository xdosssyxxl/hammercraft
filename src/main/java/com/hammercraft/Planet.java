package com.hammercraft;

import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.Level;

/** Планеты системы «Предел». */
public enum Planet {
    TERRA("terra", Level.OVERWORLD),
    KHARR("kharr", own("kharr")),
    HELDA("helda", own("helda")),
    TARR("tarr", own("tarr")),
    SILVANA("silvana", own("silvana"));

    public final String id;
    public final ResourceKey<Level> key;

    Planet(String id, ResourceKey<Level> key) {
        this.id = id;
        this.key = key;
    }

    private static ResourceKey<Level> own(String id) {
        return ResourceKey.create(Registries.DIMENSION, new ResourceLocation(Hammercraft.ID, id));
    }

    public Component title() { return Component.translatable("planet.hammercraft." + id); }
}
