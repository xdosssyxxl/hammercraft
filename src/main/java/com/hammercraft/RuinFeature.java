package com.hammercraft;

import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LanternBlock;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;
import net.minecraftforge.registries.ForgeRegistries;

/** Небольшие структуры на поверхности планет: башни, монолиты, обломки кораблей и лагеря с врагами. */
public class RuinFeature extends Feature<NoneFeatureConfiguration> {
    public RuinFeature() { super(NoneFeatureConfiguration.CODEC); }

    static Block block(String id) { return ForgeRegistries.BLOCKS.getValue(new ResourceLocation(Hammercraft.ID, id)); }

    @Override
    public boolean place(FeaturePlaceContext<NoneFeatureConfiguration> ctx) {
        WorldGenLevel level = ctx.level(); RandomSource rnd = ctx.random();
        Planet planet = null;
        for (Planet p : Planet.values()) if (p.mob() != null && level.getLevel().dimension() == p.key) planet = p;
        if (planet == null) return false;
        BlockPos o = ctx.origin();
        int min = Integer.MAX_VALUE, max = Integer.MIN_VALUE;
        for (int dx = -6; dx <= 6; dx += 3) for (int dz = -6; dz <= 6; dz += 3) {
            int h = level.getHeight(Heightmap.Types.WORLD_SURFACE_WG, o.getX() + dx, o.getZ() + dz);
            min = Math.min(min, h); max = Math.max(max, h);
        }
        if (max - min > 3 || min <= level.getSeaLevel() + 1) return false;
        Site site = new Site(level, rnd, planet, o.getX(), min, o.getZ());
        Block brick = block(planet.id + "_brick"), rock = block(planet.id + "_rock"), accent = block(planet.accent());
        site.build(brick, rock, accent);
        return true;
    }

    /** Состояние одной постройки. Генерация мира идёт в нескольких потоках, поэтому полей в самой фиче нет. */
    private static class Site {
        final WorldGenLevel level; final RandomSource rnd; final Planet planet; final int ox, oy, oz;

        Site(WorldGenLevel level, RandomSource rnd, Planet planet, int ox, int oy, int oz) {
            this.level = level; this.rnd = rnd; this.planet = planet; this.ox = ox; this.oy = oy; this.oz = oz;
        }

        void build(Block brick, Block rock, Block accent) {
        // ровная площадка
            for (int x = -7; x <= 7; x++) for (int z = -7; z <= 7; z++) {
                for (int y = -4; y <= -1; y++) set(x, y, z, rock);
                for (int y = 0; y <= 10; y++) set(x, y, z, Blocks.AIR);
            }
            switch (rnd.nextInt(4)) {
                case 0 -> tower(brick, rock, accent);
                case 1 -> monolith(brick, rock, accent);
                case 2 -> wreck(brick, rock, accent);
                default -> camp(brick, rock, accent);
            }
        }


    private void set(int dx, int dy, int dz, Block b) { level.setBlock(new BlockPos(ox + dx, oy + dy, oz + dz), b.defaultBlockState(), 2); }
    private void box(int x0, int y0, int z0, int x1, int y1, int z1, Block b) {
        for (int x = x0; x <= x1; x++) for (int z = z0; z <= z1; z++) for (int y = y0; y <= y1; y++) set(x, y, z, b);
    }
    private void ring(int r, int y0, int y1, Block b) {
        for (int x = -r; x <= r; x++) for (int z = -r; z <= r; z++)
            if (Math.max(Math.abs(x), Math.abs(z)) == r) for (int y = y0; y <= y1; y++) set(x, y, z, b);
    }
    private void chest(int dx, int dy, int dz) {
        BlockPos p = new BlockPos(ox + dx, oy + dy, oz + dz);
        level.setBlock(p, Blocks.CHEST.defaultBlockState(), 2);
        RandomizableContainerBlockEntity.setLootTable(level, rnd, p, new ResourceLocation(Hammercraft.ID, "chests/ruin_" + planet.id));
    }
    private void guard(int dx, int dy, int dz) {
        OrkEntity m = planet.mob().create(level.getLevel());
        if (m == null) return;
        m.moveTo(ox + dx + .5, oy + dy, oz + dz + .5, rnd.nextFloat() * 360F, 0F);
        m.setPersistenceRequired();
        level.addFreshEntity(m);
    }

    private void crumble(int x0, int y0, int z0, int x1, int y1, int z1, float chance) {
        for (int x = x0; x <= x1; x++) for (int z = z0; z <= z1; z++) for (int y = y0; y <= y1; y++)
            if (rnd.nextFloat() < chance) set(x, y, z, Blocks.AIR);
    }

    /** Полуразрушенная сторожевая башня с сундуком. */
    private void tower(Block brick, Block rock, Block accent) {
        ring(2, 0, 7, brick);
        box(-2, 0, -2, 2, 0, 2, rock);
        box(-1, 1, -1, 1, 7, 1, Blocks.AIR);
        set(0, 1, 2, Blocks.AIR); set(0, 2, 2, Blocks.AIR);
        set(2, 4, 0, Blocks.IRON_BARS); set(-2, 4, 0, Blocks.IRON_BARS);
        box(-2, 3, -2, 2, 3, 2, rock); box(-1, 3, -1, 1, 3, 1, Blocks.AIR);
        set(-2, 8, -2, accent); set(2, 8, 2, accent); set(2, 8, -2, accent);
        crumble(-2, 5, -2, 2, 8, 2, 0.35F);
        chest(1, 1, -1);
        set(-1, 1, -1, Blocks.LANTERN);
        guard(0, 1, 0);
    }

    /** Монолит: высокий столб в круге плит, у основания сундук. */
    private void monolith(Block brick, Block rock, Block accent) {
        for (int x = -4; x <= 4; x++) for (int z = -4; z <= 4; z++)
            if (x * x + z * z <= 20 && (x * x + z * z >= 9 || (x + z) % 2 == 0)) set(x, -1, z, brick);
        box(0, 0, 0, 0, 6 + rnd.nextInt(3), 0, accent);
        box(-1, 0, -1, 1, 0, 1, rock);
        for (int i = 0; i < 4; i++) {
            int a = (int) Math.round(Math.cos(i * Math.PI / 2) * 3), b = (int) Math.round(Math.sin(i * Math.PI / 2) * 3);
            box(a, 0, b, a, 2 + rnd.nextInt(3), b, accent);
        }
        set(1, 1, 0, Blocks.AIR); chest(1, 0, 1);
        guard(3, 0, 3); guard(-3, 0, -3);
    }

    /** Обломки разбившегося корабля. */
    private void wreck(Block brick, Block rock, Block accent) {
        for (int z = -6; z <= 6; z++) {
            int w = z < -3 ? 1 : 2;
            for (int x = -w; x <= w; x++) {
                set(x, 0, z, rnd.nextInt(5) == 0 ? rock : brick);
                if (Math.abs(x) == w) for (int y = 1; y <= 2; y++) if (rnd.nextFloat() < 0.75F) set(x, y, z, brick);
                if (z > 2 && Math.abs(x) <= w && rnd.nextFloat() < 0.5F) set(x, 3, z, brick);
            }
        }
        for (int i = 0; i < 3; i++) set(-2 + i * 2, 1, -6 - 1, accent);
        box(0, 1, 5, 0, 4, 5, accent);
        for (int z = -4; z <= 3; z += 4) { set(0, 1, z, Blocks.AIR); set(0, 2, z, Blocks.AIR); }
        set(-1, 2, -2, Blocks.IRON_BARS); set(1, 2, -2, Blocks.IRON_BARS);
        chest(0, 1, 1);
        chest(-1, 1, -4);
        guard(0, 1, -1);
    }

    /** Лагерь врагов: костёр, палатки, сундук и несколько стражей. */
    private void camp(Block brick, Block rock, Block accent) {
        set(0, 0, 0, Blocks.CAMPFIRE);
        for (int sx : new int[]{-4, 4}) {
            box(sx - 2, 0, -2, sx + 2, 0, 2, rock);
            ring(2, 0, 0, brick);
        }
        for (int sx : new int[]{-5, 5}) {
            box(sx - 2, 1, 3, sx + 2, 3, 6, brick);
            box(sx - 1, 1, 4, sx + 1, 2, 5, Blocks.AIR);
            set(sx, 1, 3, Blocks.AIR); set(sx, 2, 3, Blocks.AIR);
            level.setBlock(new BlockPos(ox + sx, oy + 2, oz + 4), Blocks.LANTERN.defaultBlockState().setValue(LanternBlock.HANGING, true), 2);
        }
        set(-5, 3, 3, accent); set(5, 3, 3, accent);
        chest(5, 1, 5);
        for (int i = 0; i < 4; i++) box(-6 + i * 4, 0, -6, -6 + i * 4, 1 + rnd.nextInt(3), -6, accent);
        guard(2, 0, 1); guard(-2, 0, 1); guard(0, 0, -3);
        if (rnd.nextBoolean()) guard(3, 0, -2);
    }
    }
}
