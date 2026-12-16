package com.hammercraft;

import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.BlockHitResult;

public class WarpBeaconBlock extends Block {
    public WarpBeaconBlock(Properties props) { super(props); }

    @Override
    public InteractionResult use(BlockState state, Level level, BlockPos pos, Player player,
                                 InteractionHand hand, BlockHitResult hit) {
        ItemStack stack = player.getItemInHand(hand);
        if (!stack.is(ModContent.WARP_CELL.get())) {
            if (!level.isClientSide) player.displayClientMessage(Component.translatable("msg.hammercraft.need_cell"), true);
            return InteractionResult.sidedSuccess(level.isClientSide);
        }
        if (player instanceof ServerPlayer sp) Network.openMenu(sp, pos);
        return InteractionResult.sidedSuccess(level.isClientSide);
    }

    /** Вызывается на сервере после выбора планеты в меню. Данным клиента не доверяем. */
    public static void jump(ServerPlayer sp, BlockPos pos, int index) {
        Block beacon = ModContent.WARP_BEACON.get();
        Level level = sp.level();
        if (index < 0 || index >= Planet.values().length || !sp.isAlive()) return;
        if (sp.distanceToSqr(pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5) > 64) return;
        if (!level.isLoaded(pos) || !level.getBlockState(pos).is(beacon)) return;

        ItemStack stack = sp.getMainHandItem().is(ModContent.WARP_CELL.get()) ? sp.getMainHandItem() : sp.getOffhandItem();
        if (!stack.is(ModContent.WARP_CELL.get())) return;

        Planet planet = Planet.values()[index];
        if (level.dimension() == planet.key) return;
        ServerLevel dest = sp.server.getLevel(planet.key);
        if (dest == null) return;

        // ищем сушу рядом: океан и реки для посадки не годятся
        int x = pos.getX(), z = pos.getZ(), y = 0;
        boolean found = false;
        for (int r = 0; r <= 160 && !found; r += 8) {
            int steps = r == 0 ? 1 : 8;
            for (int a = 0; a < steps; a++) {
                double ang = a * Math.PI / 4 + r * 0.7;
                int tx = pos.getX() + (int) (Math.cos(ang) * r), tz = pos.getZ() + (int) (Math.sin(ang) * r);
                dest.getChunk(tx >> 4, tz >> 4);
                int ty = dest.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, tx, tz);
                if (ty > dest.getSeaLevel() && ty > dest.getMinBuildHeight() + 2
                        && dest.getFluidState(new BlockPos(tx, ty - 1, tz)).isEmpty()) {
                    x = tx; z = tz; y = ty; found = true;
                    break;
                }
            }
        }
        if (!found) {
            y = Math.max(dest.getSeaLevel() + 2, 80);
            dest.setBlockAndUpdate(new BlockPos(x, y - 1, z), Blocks.OBSIDIAN.defaultBlockState());
        }
        // обратный маяк ставим рядом с точкой выхода, только в свободное место
        BlockPos back = new BlockPos(x, y, z);
        boolean exists = false;
        for (BlockPos p : BlockPos.betweenClosed(back.offset(-3, -3, -3), back.offset(3, 3, 3))) {
            if (dest.getBlockState(p).is(beacon)) { exists = true; break; }
        }
        if (!exists && dest.getBlockState(back).canBeReplaced()) dest.setBlockAndUpdate(back, beacon.defaultBlockState());

        if (!sp.getAbilities().instabuild) stack.shrink(1);
        sp.teleportTo(dest, x + 1.5, y + 1, z + 0.5, sp.getYRot(), sp.getXRot());
        dest.playSound(null, sp.blockPosition(), SoundEvents.PORTAL_TRAVEL, SoundSource.PLAYERS, 0.5F, 0.7F);
        Outposts.tryBuild(dest, planet, back, sp);
        // варп опасен
        if (sp.getRandom().nextInt(100) < 20) {
            sp.addEffect(new MobEffectInstance(MobEffects.CONFUSION, 300));
            sp.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 100));
            sp.displayClientMessage(Component.translatable("msg.hammercraft.warp_storm"), true);
        }
    }
}
