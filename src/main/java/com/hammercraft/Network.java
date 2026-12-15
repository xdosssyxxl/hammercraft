package com.hammercraft;

import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.PacketDistributor;
import net.minecraftforge.network.simple.SimpleChannel;

import java.util.Optional;

public class Network {
    private static final String VERSION = "1";
    public static final SimpleChannel CHANNEL = NetworkRegistry.newSimpleChannel(
            new ResourceLocation(Hammercraft.ID, "main"), () -> VERSION, VERSION::equals, VERSION::equals);

    public record OpenMenu(BlockPos pos) {}
    public record Jump(BlockPos pos, int planet) {}

    public static void register() {
        CHANNEL.registerMessage(0, OpenMenu.class,
                (msg, buf) -> buf.writeBlockPos(msg.pos()),
                buf -> new OpenMenu(buf.readBlockPos()),
                (msg, ctx) -> {
                    ctx.get().enqueueWork(() -> DistExecutor.unsafeRunWhenOn(Dist.CLIENT,
                            () -> () -> WarpScreen.open(msg.pos())));
                    ctx.get().setPacketHandled(true);
                }, Optional.of(NetworkDirection.PLAY_TO_CLIENT));
        CHANNEL.registerMessage(1, Jump.class,
                (msg, buf) -> { buf.writeBlockPos(msg.pos()); buf.writeVarInt(msg.planet()); },
                buf -> new Jump(buf.readBlockPos(), buf.readVarInt()),
                (msg, ctx) -> {
                    ctx.get().enqueueWork(() -> {
                        ServerPlayer player = ctx.get().getSender();
                        if (player != null) WarpBeaconBlock.jump(player, msg.pos(), msg.planet());
                    });
                    ctx.get().setPacketHandled(true);
                }, Optional.of(NetworkDirection.PLAY_TO_SERVER));
    }

    public static void openMenu(ServerPlayer player, BlockPos pos) {
        CHANNEL.send(PacketDistributor.PLAYER.with(() -> player), new OpenMenu(pos));
    }
}
