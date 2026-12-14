package com.hammercraft;

import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ArmorItem;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

@Mod.EventBusSubscriber(modid = Hammercraft.ID)
public class PlayerEvents {
    @SubscribeEvent
    public static void onLogin(PlayerEvent.PlayerLoggedInEvent e) { Mutation.apply(e.getEntity()); }

    @SubscribeEvent
    public static void onRespawn(PlayerEvent.PlayerRespawnEvent e) {
        Mutation.apply(e.getEntity());
        e.getEntity().setHealth(e.getEntity().getMaxHealth());
    }

    // Бонус полного комплекта доступен только Астартес и Примарху
    @SubscribeEvent
    public static void onTick(TickEvent.PlayerTickEvent e) {
        Player p = e.player;
        if (e.phase != TickEvent.Phase.END || p.level().isClientSide || p.tickCount % 40 != 0) return;
        if (Mutation.stage(p) < 3) return;
        Legion set = null;
        for (EquipmentSlot slot : new EquipmentSlot[]{EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET}) {
            if (!(p.getItemBySlot(slot).getItem() instanceof ArmorItem a) || !(a.getMaterial() instanceof Legion l)) return;
            if (set != null && set != l) return;
            set = l;
        }
        MobEffect effect = switch (set) {
            case AMBER_GUARD -> MobEffects.REGENERATION;
            case JADE_SPEARS -> MobEffects.DAMAGE_RESISTANCE;
            case ASH_OWLS -> MobEffects.NIGHT_VISION;
            case TIDE_WATCH -> MobEffects.JUMP;
            case DAWN_HERONS -> MobEffects.DIG_SPEED;
            case MOSS_SERPENTS -> MobEffects.DAMAGE_BOOST;
        };
        p.addEffect(new MobEffectInstance(effect, 320, 0, true, false));
    }
}
