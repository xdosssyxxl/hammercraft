package com.hammercraft;

import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EntityType;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import software.bernie.geckolib.model.DefaultedEntityGeoModel;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

@Mod.EventBusSubscriber(modid = Hammercraft.ID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public class ClientEvents {
    @SubscribeEvent
    public static void renderers(EntityRenderersEvent.RegisterRenderers e) {
        mob(e, ModContent.ORK.get(), "ork");
        mob(e, ModContent.FROST_WALKER.get(), "frost_walker");
        mob(e, ModContent.RUST_AUTOMATON.get(), "rust_automaton");
        mob(e, ModContent.SPORE_HUNTER.get(), "spore_hunter");
        mob(e, ModContent.ASH_BORN.get(), "ash_born");
        mob(e, ModContent.BONE_RAIDER.get(), "bone_raider");
        mob(e, ModContent.TIDE_STALKER.get(), "tide_stalker");
    }

    private static void mob(EntityRenderersEvent.RegisterRenderers e, EntityType<OrkEntity> type, String name) {
        e.registerEntityRenderer(type, ctx -> new GeoEntityRenderer<OrkEntity>(ctx,
                new DefaultedEntityGeoModel<OrkEntity>(new ResourceLocation(Hammercraft.ID, name), true)));
    }
}
