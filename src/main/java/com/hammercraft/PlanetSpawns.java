package com.hammercraft;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Местные враги появляются вокруг игрока. Делаем это кодом, чтобы не менять биомы родного мира. */
@Mod.EventBusSubscriber(modid = Hammercraft.ID)
public class PlanetSpawns {
    @SubscribeEvent
    public static void onTick(TickEvent.PlayerTickEvent e) {
        if (e.phase != TickEvent.Phase.END || !(e.player instanceof ServerPlayer player) || player.tickCount % 300 != 0) return;
        ServerLevel level = player.serverLevel();
        if (level.getDifficulty() == Difficulty.PEACEFUL || !level.getGameRules().getBoolean(GameRules.RULE_DOMOBSPAWNING)
                || player.isSpectator()) return;

        for (Planet planet : Planet.values()) {
            if (planet.mob() == null || level.dimension() != planet.key) continue;
            if (level.getEntitiesOfClass(OrkEntity.class, player.getBoundingBox().inflate(48)).size() >= 4) return;

            double angle = player.getRandom().nextDouble() * Math.PI * 2;
            int distance = 24 + player.getRandom().nextInt(12);
            int x = player.getBlockX() + (int) (Math.cos(angle) * distance);
            int z = player.getBlockZ() + (int) (Math.sin(angle) * distance);
            if (!level.hasChunk(x >> 4, z >> 4)) return;
            BlockPos pos = new BlockPos(x, level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z), z);
            if (level.getFluidState(pos.below()).isEmpty()) planet.mob().spawn(level, pos, MobSpawnType.EVENT);
        }
    }
}
