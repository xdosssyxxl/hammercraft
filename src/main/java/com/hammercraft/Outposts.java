package com.hammercraft;

import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LanternBlock;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.ForgeRegistries;

import java.util.HashMap;
import java.util.Map;
import java.util.Random;

/**
 * Вражеские базы. При первом прибытии на планету варп-сканер сообщает примерные координаты базы
 * в 180-260 блоках от точки посадки. Сама база строится, когда игрок подходит ближе 56 блоков.
 */
@Mod.EventBusSubscriber(modid = Hammercraft.ID)
public class Outposts extends SavedData {
    /** ключ области -> {x, z, построена(0/1)} */
    private final Map<String, int[]> sites = new HashMap<>();

    private static Outposts load(CompoundTag tag) {
        Outposts data = new Outposts();
        for (String key : tag.getAllKeys()) {
            int[] a = tag.getIntArray(key);
            if (a.length == 3) data.sites.put(key, a);
        }
        return data;
    }

    @Override
    public CompoundTag save(CompoundTag tag) {
        sites.forEach(tag::putIntArray);
        return tag;
    }

    private static Outposts get(ServerLevel level) {
        return level.getDataStorage().computeIfAbsent(Outposts::load, Outposts::new, "hammercraft_bases");
    }

    private static Block block(String id) {
        return ForgeRegistries.BLOCKS.getValue(new ResourceLocation(Hammercraft.ID, id));
    }

    private static Planet planetOf(ServerLevel level) {
        for (Planet p : Planet.values()) if (p.mob() != null && level.dimension() == p.key) return p;
        return null;
    }

    public static void tryBuild(ServerLevel level, Planet planet, BlockPos landing, ServerPlayer player) {
        if (planet.mob() == null) return;
        Outposts data = get(level);
        String key = (landing.getX() >> 9) + "_" + (landing.getZ() >> 9);
        int[] site = data.sites.get(key);
        if (site == null) {
            Random r = new Random(level.getSeed() ^ key.hashCode() * 31L);
            double angle = r.nextDouble() * Math.PI * 2;
            double dist = 180 + r.nextInt(81);
            site = new int[]{landing.getX() + (int) (Math.cos(angle) * dist), landing.getZ() + (int) (Math.sin(angle) * dist), 0};
            data.sites.put(key, site);
            data.setDirty();
        }
        if (site[2] == 0) {
            player.sendSystemMessage(Component.translatable("msg.hammercraft.base_signal", Math.round(site[0] / 10.0) * 10, Math.round(site[1] / 10.0) * 10));
        }
    }

    @SubscribeEvent
    public static void onTick(TickEvent.PlayerTickEvent e) {
        if (e.phase != TickEvent.Phase.END || !(e.player instanceof ServerPlayer p) || p.tickCount % 40 != 0) return;
        ServerLevel level = p.serverLevel();
        Planet planet = planetOf(level);
        if (planet == null) return;
        Outposts data = get(level);
        for (int[] s : data.sites.values()) {
            if (s[2] == 1) continue;
            double dx = p.getX() - s[0], dz = p.getZ() - s[1];
            if (dx * dx + dz * dz > 56 * 56) continue;
            boolean loaded = true;
            for (int ox : new int[]{-20, 20}) for (int oz : new int[]{-20, 20})
                loaded &= level.hasChunkAt(new BlockPos(s[0] + ox, 64, s[1] + oz));
            if (!loaded) continue;
            s[2] = 1;
            data.setDirty();
            new Builder(level, planet, s[0], s[1]).build();
            p.sendSystemMessage(Component.translatable("msg.hammercraft.base_near"));
        }
    }

    private static class Builder {
        final ServerLevel l; final Planet planet; final int cx, cz; int y;
        final Block brick, rock, accent;

        Builder(ServerLevel l, Planet planet, int cx, int cz) {
            this.l = l; this.planet = planet; this.cx = cx; this.cz = cz;
            brick = block(planet.id + "_brick"); rock = block(planet.id + "_rock");
            accent = block(switch (planet) {
                case HELDA -> "helda_crystal"; case TARR -> "tarr_wreck"; case SILVANA -> "silvana_trunk"; default -> "kharr_spike";
            });
        }

        void set(int dx, int dy, int dz, Block b) { l.setBlock(new BlockPos(cx + dx, y + dy, cz + dz), b.defaultBlockState(), 2); }
        void box(int x0, int y0, int z0, int x1, int y1, int z1, Block b) {
            for (int x = x0; x <= x1; x++) for (int z = z0; z <= z1; z++) for (int h = y0; h <= y1; h++) set(x, h, z, b);
        }
        void ring(int mx, int mz, int r, int y0, int y1, Block b) {
            for (int x = -r; x <= r; x++) for (int z = -r; z <= r; z++)
                if (Math.max(Math.abs(x), Math.abs(z)) == r) for (int h = y0; h <= y1; h++) set(mx + x, h, mz + z, b);
        }
        void crenel(int mx, int mz, int r, int h, Block b) {
            for (int x = -r; x <= r; x++) for (int z = -r; z <= r; z++)
                if (Math.max(Math.abs(x), Math.abs(z)) == r && (x + z) % 2 == 0) set(mx + x, h, mz + z, b);
        }
        void lantern(int dx, int dy, int dz) {
            l.setBlock(new BlockPos(cx + dx, y + dy, cz + dz), Blocks.LANTERN.defaultBlockState().setValue(LanternBlock.HANGING, true), 2);
        }
        void chest(int dx, int dy, int dz, String table) {
            BlockPos p = new BlockPos(cx + dx, y + dy, cz + dz);
            l.setBlock(p, Blocks.CHEST.defaultBlockState(), 2);
            RandomizableContainerBlockEntity.setLootTable(l, l.getRandom(), p, new ResourceLocation(Hammercraft.ID, "chests/" + table));
        }
        void guard(int dx, int dy, int dz, boolean chief) {
            var m = planet.mob().spawn(l, new BlockPos(cx + dx, y + dy, cz + dz), MobSpawnType.EVENT);
            if (m == null) return;
            m.setPersistenceRequired();
            if (chief) {
                m.getAttribute(Attributes.MAX_HEALTH).setBaseValue(90);
                m.setHealth(90);
                m.getAttribute(Attributes.ATTACK_DAMAGE).setBaseValue(9);
                m.getAttribute(Attributes.KNOCKBACK_RESISTANCE).setBaseValue(0.6);
                m.setCustomName(Component.translatable("name.hammercraft.chief"));
                m.setCustomNameVisible(true);
                m.setItemSlot(EquipmentSlot.HEAD, new ItemStack(Items.IRON_HELMET));
                m.setItemSlot(EquipmentSlot.CHEST, new ItemStack(Items.IRON_CHESTPLATE));
                m.setDropChance(EquipmentSlot.HEAD, 0.1F);
                m.setDropChance(EquipmentSlot.CHEST, 0.1F);
            }
        }

        void build() {
            int sum = 0;
            for (int ox = -12; ox <= 12; ox += 12) for (int oz = -12; oz <= 12; oz += 12) {
                int hx = cx + ox, hz = cz + oz; l.getChunk(hx >> 4, hz >> 4);
                sum += l.getHeight(Heightmap.Types.WORLD_SURFACE_WG, hx, hz);
            }
            y = Math.round(sum / 9f);

            // площадка и очистка объёма
            for (int x = -18; x <= 18; x++) for (int z = -18; z <= 18; z++) {
                for (int h = -8; h <= -1; h++) set(x, h, z, rock);
                if (Math.abs(x) <= 17 && Math.abs(z) <= 17) for (int h = 0; h <= 14; h++) set(x, h, z, Blocks.AIR);
            }
            box(-15, -1, -15, 15, -1, 15, brick);

            // внешняя стена с зубцами и воротами с юга
            ring(0, 0, 15, 0, 4, brick); crenel(0, 0, 15, 5, brick);
            box(-2, 0, 15, 2, 4, 15, Blocks.AIR);
            box(-3, 0, 15, -3, 6, 15, accent); box(3, 0, 15, 3, 6, 15, accent);
            box(-2, 5, 15, 2, 5, 15, rock);

            // угловые башни
            for (int sx : new int[]{-15, 15}) for (int sz : new int[]{-15, 15}) {
                int gx = Integer.signum(sx), gz = Integer.signum(sz);
                ring(sx, sz, 2, 0, 9, brick);
                box(sx - 1, 0, sz - 1, sx + 1, 8, sz + 1, Blocks.AIR);
                box(sx - 2, 10, sz - 2, sx + 2, 10, sz + 2, rock);
                crenel(sx, sz, 2, 11, brick);
                set(sx - 2 * gx, 0, sz, Blocks.AIR); set(sx - 2 * gx, 1, sz, Blocks.AIR); set(sx - 2 * gx, 2, sz, Blocks.AIR);
                set(sx + 2 * gx, 3, sz, Blocks.IRON_BARS); set(sx, 3, sz + 2 * gz, Blocks.IRON_BARS); set(sx + 2 * gx, 7, sz, Blocks.IRON_BARS);
                lantern(sx, 9, sz);
                chest(sx + gx, 0, sz + gz, "outpost_minor_" + planet.id);
                guard(sx, 0, sz, false);
            }

            // главный зал
            box(-5, -1, -5, 5, -1, 5, brick);
            ring(0, 0, 5, 0, 6, brick);
            box(-4, 0, -4, 4, 6, 4, Blocks.AIR);
            box(-5, 7, -5, 5, 7, 5, rock); crenel(0, 0, 5, 8, brick);
            box(-1, 0, 5, 1, 2, 5, Blocks.AIR);
            for (int o : new int[]{-2, 2}) { for (int h = 2; h <= 3; h++) { set(5, h, o, Blocks.IRON_BARS); set(-5, h, o, Blocks.IRON_BARS); set(o, h, -5, Blocks.IRON_BARS); } }
            for (int x : new int[]{-3, 3}) for (int z : new int[]{-3, 3}) box(x, 0, z, x, 5, z, accent);
            lantern(0, 6, 0); lantern(-3, 6, 0); lantern(3, 6, 0);
            chest(0, 0, -4, "outpost_" + planet.id);
            guard(0, 0, 0, true); guard(-2, 0, 2, false); guard(2, 0, 2, false);

            // казармы
            for (int hx : new int[]{-9, 9}) {
                int hz = -8;
                box(hx - 3, 0, hz - 2, hx + 3, 2, hz + 2, rock);
                box(hx - 2, 0, hz - 1, hx + 2, 2, hz + 1, Blocks.AIR);
                box(hx - 3, 3, hz - 2, hx + 3, 3, hz + 2, brick);
                set(hx, 0, hz + 2, Blocks.AIR); set(hx, 1, hz + 2, Blocks.AIR);
                lantern(hx, 2, hz);
                chest(hx + 2, 0, hz - 1, "outpost_minor_" + planet.id);
                guard(hx, 0, hz, false);
            }

            // двор: костры, столбы с фонарями, патруль
            for (int px : new int[]{-8, 8}) { box(px, 0, 8, px, 2, 8, accent); set(px, 3, 8, Blocks.LANTERN); }
            set(-5, 0, 11, Blocks.CAMPFIRE); set(5, 0, 11, Blocks.CAMPFIRE);
            guard(-4, 0, 6, false); guard(4, 0, 6, false); guard(0, 0, -10, false);

            // частокол снаружи
            for (int x = -17; x <= 17; x++) for (int z = -17; z <= 17; z++) {
                if (Math.max(Math.abs(x), Math.abs(z)) != 17 || Math.floorMod(x + z, 3) != 0) continue;
                if (z == 17 && Math.abs(x) <= 4) continue;
                box(x, 0, z, x, 2 + Math.floorMod(x, 2), z, accent);
            }
        }
    }
}
