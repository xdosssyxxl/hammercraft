package com.hammercraft;

import net.minecraft.client.renderer.entity.ZombieRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

@Mod.EventBusSubscriber(modid = Hammercraft.ID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public class ClientEvents {
    @SubscribeEvent
    public static void renderers(EntityRenderersEvent.RegisterRenderers e) {
        mob(e, ModContent.ORK.get(), "ork");
        mob(e, ModContent.FROST_WALKER.get(), "frost_walker");
        mob(e, ModContent.RUST_AUTOMATON.get(), "rust_automaton");
        mob(e, ModContent.SPORE_HUNTER.get(), "spore_hunter");
    }

    private static void mob(EntityRenderersEvent.RegisterRenderers e, EntityType<OrkEntity> type, String name) {
        ResourceLocation texture = new ResourceLocation(Hammercraft.ID, "textures/entity/" + name + ".png");
        e.registerEntityRenderer(type, ctx -> new ZombieRenderer(ctx) {
            @Override public ResourceLocation getTextureLocation(Zombie z) { return texture; }
        });
    }
}
