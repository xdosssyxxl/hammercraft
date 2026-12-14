package com.hammercraft;

import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

public class GeneSeedItem extends Item {
    private final int from;
    private final int chance;

    public GeneSeedItem(int from, int chance, Properties props) {
        super(props);
        this.from = from;
        this.chance = chance;
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (level.isClientSide) return InteractionResultHolder.success(stack);

        int stage = Mutation.stage(player);
        if (stage != from) {
            player.displayClientMessage(Component.translatable("msg.hammercraft.wrong_stage", stage, from), true);
            return InteractionResultHolder.fail(stack);
        }
        int flaws = Mutation.flaws(player);
        if (player.getRandom().nextInt(100) < chance) {
            Mutation.set(player, stage + 1, flaws);
            player.setHealth(player.getMaxHealth());
            player.addEffect(new MobEffectInstance(MobEffects.CONFUSION, 200));
            player.displayClientMessage(Component.translatable("msg.hammercraft.success", stage + 1), false);
        } else {
            boolean flaw = player.getRandom().nextInt(4) == 0 && flaws < 3;
            Mutation.set(player, Math.max(0, stage - 1), flaw ? flaws + 1 : flaws);
            player.addEffect(new MobEffectInstance(MobEffects.WITHER, 160, 1));
            player.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 2400));
            player.addEffect(new MobEffectInstance(MobEffects.CONFUSION, 400));
            player.displayClientMessage(Component.translatable(flaw ? "msg.hammercraft.flaw" : "msg.hammercraft.fail"), false);
        }
        if (!player.getAbilities().instabuild) stack.shrink(1);
        return InteractionResultHolder.consume(stack);
    }
}
