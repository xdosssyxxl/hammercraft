package com.hammercraft;

import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraftforge.registries.ForgeRegistries;

import java.util.HashSet;
import java.util.Set;

/** Аванпост строится при первом прибытии в область 512x512 блоков на планете. */
public class Outposts extends SavedData {
    private final Set<String> built = new HashSet<>();

    private static Outposts load(CompoundTag tag) {
        Outposts data = new Outposts();
        data.built.addAll(tag.getCompound("built").getAllKeys());
        return data;
    }

    @Override
    public CompoundTag save(CompoundTag tag) {
        CompoundTag list = new CompoundTag();
        built.forEach(key -> list.putBoolean(key, true));
        tag.put("built", list);
        return tag;
    }

    private static Block block(String id) {
        return ForgeRegistries.BLOCKS.getValue(new ResourceLocation(Hammercraft.ID, id));
    }

    public static void tryBuild(ServerLevel level, Planet planet, BlockPos landing, ServerPlayer player) {
        if (planet.mob() == null) return;
        Outposts data = level.getDataStorage().computeIfAbsent(Outposts::load, Outposts::new, "hammercraft_outposts");
        String key = (landing.getX() >> 9) + "_" + (landing.getZ() >> 9);
        if (!data.built.add(key)) return;
        data.setDirty();

        int cx = landing.getX() + 40, cz = landing.getZ() + 24;
        for (int dx = -5; dx <= 5; dx += 5)
            for (int dz = -5; dz <= 5; dz += 5) level.getChunk((cx + dx) >> 4, (cz + dz) >> 4);
        int y = Math.max(level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, cx, cz), level.getSeaLevel() + 1);

        var brick = block(planet.id + "_brick");
        var rock = block(planet.id + "_rock");
        for (int dx = -5; dx <= 5; dx++) {
            for (int dz = -5; dz <= 5; dz++) {
                boolean wall = Math.abs(dx) == 5 || Math.abs(dz) == 5;
                boolean corner = Math.abs(dx) == 5 && Math.abs(dz) == 5;
                boolean gate = dx == -5 && Math.abs(dz) <= 1;
                for (int dy = -4; dy <= 6; dy++) {
                    BlockPos p = new BlockPos(cx + dx, y + dy, cz + dz);
                    var block = Blocks.AIR;
                    if (dy < 0) block = rock;
                    else if (corner && dy <= 3) block = brick;
                    else if (wall && !gate && dy <= 1) block = brick;
                    level.setBlock(p, block.defaultBlockState(), 2);
                }
                if (corner) level.setBlock(new BlockPos(cx + dx, y + 4, cz + dz), Blocks.LANTERN.defaultBlockState(), 2);
            }
        }

        BlockPos chest = new BlockPos(cx + 3, y, cz);
        level.setBlock(chest, Blocks.CHEST.defaultBlockState(), 2);
        RandomizableContainerBlockEntity.setLootTable(level, level.getRandom(), chest,
                new ResourceLocation(Hammercraft.ID, "chests/outpost_" + planet.id));

        for (int i = -1; i <= 1; i++) {
            OrkEntity guard = planet.mob().spawn(level, new BlockPos(cx, y, cz + i * 2), MobSpawnType.EVENT);
            if (guard != null) {
                guard.setBaby(false);
                guard.setPersistenceRequired();
            }
        }
        player.sendSystemMessage(Component.translatable("msg.hammercraft.outpost", cx, y, cz));
    }
}
