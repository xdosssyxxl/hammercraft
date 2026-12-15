package com.hammercraft;

import net.minecraft.client.Minecraft;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeDeformation;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.LivingEntity;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Броня с объёмными наплечниками. */
@Mod.EventBusSubscriber(modid = Hammercraft.ID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public class ArmorModels {
    private static final ModelLayerLocation PAULDRONS =
            new ModelLayerLocation(new ResourceLocation(Hammercraft.ID, "pauldron_armor"), "main");
    private static HumanoidModel<LivingEntity> model;

    @SubscribeEvent
    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions e) {
        e.registerLayerDefinition(PAULDRONS, ArmorModels::create);
        model = null;
    }

    private static LayerDefinition create() {
        MeshDefinition mesh = HumanoidModel.createMesh(new CubeDeformation(1.0F), 0.0F);
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("hat", CubeListBuilder.create(), PartPose.ZERO); // место в текстуре занято наплечниками
        root.getChild("right_arm").addOrReplaceChild("right_pauldron", CubeListBuilder.create()
                .texOffs(32, 0).addBox(-5.0F, -3.0F, -3.0F, 5, 5, 6, new CubeDeformation(1.25F)), PartPose.ZERO);
        root.getChild("left_arm").addOrReplaceChild("left_pauldron", CubeListBuilder.create()
                .texOffs(32, 0).mirror().addBox(0.0F, -3.0F, -3.0F, 5, 5, 6, new CubeDeformation(1.25F)), PartPose.ZERO);
        return LayerDefinition.create(mesh, 64, 32);
    }

    public static HumanoidModel<LivingEntity> pauldrons() {
        if (model == null) model = new HumanoidModel<>(Minecraft.getInstance().getEntityModels().bakeLayer(PAULDRONS));
        return model;
    }
}
