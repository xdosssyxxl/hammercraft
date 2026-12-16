package com.hammercraft;

import net.minecraft.world.entity.SpawnPlacements;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraftforge.event.entity.EntityAttributeCreationEvent;
import net.minecraftforge.event.entity.SpawnPlacementRegisterEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

@Mod.EventBusSubscriber(modid = Hammercraft.ID, bus = Mod.EventBusSubscriber.Bus.MOD)
public class ModEvents {
    @SubscribeEvent
    public static void attributes(EntityAttributeCreationEvent e) {
        e.put(ModContent.ORK.get(), OrkEntity.attributes().build());
        e.put(ModContent.FROST_WALKER.get(), OrkEntity.attributes(26, 4, 0.24, 2).build());
        e.put(ModContent.RUST_AUTOMATON.get(), OrkEntity.attributes(40, 6, 0.2, 12).build());
        e.put(ModContent.SPORE_HUNTER.get(), OrkEntity.attributes(20, 4, 0.32, 0).build());
        e.put(ModContent.ASH_BORN.get(), OrkEntity.attributes(44, 7, 0.23, 4).build());
        e.put(ModContent.BONE_RAIDER.get(), OrkEntity.attributes(24, 5, 0.3, 2).build());
        e.put(ModContent.TIDE_STALKER.get(), OrkEntity.attributes(28, 5, 0.27, 1).build());
    }

    @SubscribeEvent
    public static void spawns(SpawnPlacementRegisterEvent e) {
        e.register(ModContent.ORK.get(), SpawnPlacements.Type.ON_GROUND, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                Monster::checkMonsterSpawnRules, SpawnPlacementRegisterEvent.Operation.REPLACE);
    }
}
