package com.hammercraft;

import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;

@Mod(Hammercraft.ID)
public class Hammercraft {
    public static final String ID = "hammercraft";

    public Hammercraft() {
        IEventBus bus = FMLJavaModLoadingContext.get().getModEventBus();
        ModContent.BLOCKS.register(bus);
        ModContent.ITEMS.register(bus);
        ModContent.ENTITIES.register(bus);
        ModContent.TABS.register(bus);
        ModContent.FEATURES.register(bus);
        Network.register();
    }
}
