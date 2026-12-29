package com.aetheria.world;

import com.aetheria.AetheriaMod;
import com.aetheria.registry.ModBlocks;
import com.aetheria.rpg.RpgEvents;
import com.aetheria.rpg.RpgStateManager;
import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.Heightmap;
import net.minecraft.world.World;

import java.util.Locale;
import java.util.Set;

/**
 * Gerencia teleporte seguro e construção idempotente dos 3 santuários monumentais:
 * - Umbra Pyra Vaulted Cathedral (Nether)
 * - Éter Celeste Sanctuary (aetheria:aether)
 * - Abismo Estelar Star Citadel (aetheria:void_realm)
 */
public final class DimensionArchitect {

    public static final RegistryKey<World> OVERWORLD = World.OVERWORLD;
    public static final RegistryKey<World> NETHER = World.NETHER;
    public static final RegistryKey<World> AETHER = RegistryKey.of(RegistryKeys.WORLD, AetheriaMod.id("aether"));
    public static final RegistryKey<World> VOID_REALM = RegistryKey.of(RegistryKeys.WORLD, AetheriaMod.id("void_realm"));

    public static final int NETHER_X = 64;
    public static final int NETHER_Z = 64;
    public static final int AETHER_X = 0;
    public static final int AETHER_Y = 72;
    public static final int AETHER_Z = 0;
    public static final int VOID_X = 0;
    public static final int VOID_Y = 68;
    public static final int VOID_Z = 0;

    private DimensionArchitect() {
    }

    public static String getRealmName(ServerWorld world) {
        if (world == null) {
            return "Overworld";
        }
        RegistryKey<World> key = world.getRegistryKey();
        if (key.equals(NETHER)) {
            return "Umbra Pyra";
        }
        if (key.equals(AETHER)) {
            return "Éter Celeste";
        }
        if (key.equals(VOID_REALM)) {
            return "Abismo Estelar";
        }
        return "Overworld";
    }

    public static String getRealmSlug(ServerWorld world) {
        if (world == null) {
            return "overworld";
        }
        RegistryKey<World> key = world.getRegistryKey();
        if (key.equals(NETHER)) {
            return "nether";
        }
        if (key.equals(AETHER)) {
            return "aether";
        }
        if (key.equals(VOID_REALM)) {
            return "void";
        }
        return "overworld";
    }

    public static RegistryKey<World> resolveRealmKey(String realm) {
        if (realm == null) {
            return OVERWORLD;
        }
        return switch (realm.trim().toLowerCase(Locale.ROOT)) {
            case "nether", "umbra", "umbra_pyra", "pyra" -> NETHER;
            case "aether", "eter", "éter", "eter_celeste" -> AETHER;
            case "void", "void_realm", "abismo", "abismo_estelar" -> VOID_REALM;
            default -> OVERWORLD;
        };
    }

    public static void cycleRealm(ServerPlayerEntity player) {
        if (player == null) {
            return;
        }
        String current = getRealmSlug(player.getServerWorld());
        RegistryKey<World> next = switch (current) {
            case "overworld" -> NETHER;
            case "nether" -> AETHER;
            case "aether" -> VOID_REALM;
            default -> OVERWORLD;
        };
        safeTeleport(player, next);
    }

    public static void safeTeleportByName(ServerPlayerEntity player, String realm) {
        safeTeleport(player, resolveRealmKey(realm));
    }

    public static void safeTeleport(ServerPlayerEntity player, RegistryKey<World> realmKey) {
        if (player == null) {
            return;
        }
        MinecraftServer server = player.getServer();
        if (server == null) {
            return;
        }
        ServerWorld targetWorld = server.getWorld(realmKey);
        if (targetWorld == null) {
            player.sendMessage(Text.literal("§c[Aetheria] Dimensão não disponível neste mundo."), false);
            return;
        }

        RpgStateManager state = RpgStateManager.get(server);
        int requiredLevel = realmKey.equals(NETHER) ? 5 : realmKey.equals(AETHER) ? 8 : realmKey.equals(VOID_REALM) ? 12 : 1;
        int playerLevel = state.getOrCreatePlayer(player.getUuid()).level;
        if (playerLevel < requiredLevel) {
            String realmName = realmKey.equals(NETHER) ? "Umbra Pyra" : realmKey.equals(AETHER) ? "Éter Celeste" : realmKey.equals(VOID_REALM) ? "Abismo Estelar" : "Overworld";
            player.sendMessage(Text.literal("§c[Aetheria] " + realmName + " exige Nível " + requiredLevel + "+ (você está no Nv." + playerLevel + ")."), false);
            return;
        }
        double destX;
        double destY;
        double destZ;

        if (realmKey.equals(NETHER)) {
            int anchorY = ensureNetherCathedral(targetWorld, state);
            destX = NETHER_X + 0.5;
            destY = anchorY + 2.2;
            destZ = NETHER_Z + 0.5;
        } else if (realmKey.equals(AETHER)) {
            ensureAetherSanctuary(targetWorld, state);
            destX = AETHER_X + 0.5;
            destY = AETHER_Y + 1.2;
            destZ = AETHER_Z + 0.5;
        } else if (realmKey.equals(VOID_REALM)) {
            ensureVoidCitadel(targetWorld, state);
            destX = VOID_X + 0.5;
            destY = VOID_Y + 1.2;
            destZ = VOID_Z + 0.5;
        } else {
            BlockPos spawnPos = targetWorld.getSpawnPos();
            targetWorld.getChunk(spawnPos.getX() >> 4, spawnPos.getZ() >> 4);
            int topY = targetWorld.getTopY(Heightmap.Type.MOTION_BLOCKING_NO_LEAVES, spawnPos.getX(), spawnPos.getZ());
            int safeY = Math.max(targetWorld.getBottomY() + 2, topY);
            destX = spawnPos.getX() + 0.5;
            destY = safeY + 0.5;
            destZ = spawnPos.getZ() + 0.5;
        }

        // Pré-buffs de segurança antes da travessia
        player.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOW_FALLING, 160, 0, false, false));
        player.addStatusEffect(new StatusEffectInstance(StatusEffects.RESISTANCE, 120, 3, false, false));
        player.addStatusEffect(new StatusEffectInstance(StatusEffects.FIRE_RESISTANCE, 180, 0, false, false));

        // Garante espaço aéreo limpo e piso sólido no ponto exato de pouso
        BlockPos landing = BlockPos.ofFloored(destX, destY, destZ);
        if (targetWorld.getBlockState(landing.down()).isAir()) {
            targetWorld.setBlockState(landing.down(), ModBlocks.PORTAL_CORE_BLOCK.getDefaultState(), Block.NOTIFY_ALL);
        }
        targetWorld.setBlockState(landing, Blocks.AIR.getDefaultState(), Block.NOTIFY_ALL);
        targetWorld.setBlockState(landing.up(), Blocks.AIR.getDefaultState(), Block.NOTIFY_ALL);

        ServerWorld origin = player.getServerWorld();
        origin.spawnParticles(ParticleTypes.END_ROD, player.getX(), player.getY() + 1.0, player.getZ(), 14, 0.5, 0.7, 0.5, 0.04);

        player.teleport(targetWorld, destX, destY, destZ, Set.of(), player.getYaw(), player.getPitch(), false);
        player.setVelocity(0, 0, 0);
        player.velocityModified = true;
        player.fallDistance = 0.0f;

        targetWorld.playSound(null, landing, SoundEvents.ENTITY_ENDERMAN_TELEPORT, SoundCategory.PLAYERS, 1.0f, 1.0f);
        targetWorld.spawnParticles(ParticleTypes.PORTAL, destX, destY + 1.0, destZ, 24, 0.6, 0.9, 0.6, 0.08);

        String realmDisplay = getRealmName(targetWorld);
        player.sendMessage(Text.literal("§b✦ Travessia concluída: §e" + realmDisplay + "§7."), true);
        player.sendMessage(Text.literal("§6[Aetheria]§r Bem-vindo a §b" + realmDisplay + "§r!"), false);
        RpgEvents.syncPlayer(player);
    }

    // -------------------------------------------------------------------------
    // 1) Umbra Pyra Vaulted Cathedral (Nether)
    // -------------------------------------------------------------------------
    public static int ensureNetherCathedral(ServerWorld nether, RpgStateManager state) {
        int anchorY = state.getNetherAnchorY();
        BlockPos corePos = new BlockPos(NETHER_X, anchorY + 1, NETHER_Z);
        nether.getChunk(NETHER_X >> 4, NETHER_Z >> 4);
        if (state.isNetherCitadelBuilt() && nether.getBlockState(corePos).isOf(ModBlocks.PORTAL_CORE_BLOCK)) {
            return anchorY;
        }
        anchorY = findNetherCavernY(nether, NETHER_X, NETHER_Z);
        buildNetherCathedral(nether, NETHER_X, anchorY, NETHER_Z);
        state.setNetherCitadelBuilt(true, anchorY);
        return anchorY;
    }

    private static int findNetherCavernY(ServerWorld nether, int cx, int cz) {
        int bestY = 66;
        int bestOpen = -1;
        BlockPos.Mutable mut = new BlockPos.Mutable();
        for (int y = 38; y <= 90; y++) {
            int open = 0;
            for (int dy = 1; dy <= 10; dy++) {
                mut.set(cx, y + dy, cz);
                if (nether.getBlockState(mut).isAir()) {
                    open++;
                } else {
                    break;
                }
            }
            mut.set(cx, y, cz);
            boolean solidFloor = !nether.getBlockState(mut).isAir() && nether.getBlockState(mut).getFluidState().isEmpty();
            if (open >= 6 && solidFloor && open > bestOpen) {
                bestOpen = open;
                bestY = y;
            }
        }
        return bestY;
    }

    private static void buildNetherCathedral(ServerWorld world, int x, int y, int z) {
        BlockState air = Blocks.AIR.getDefaultState();
        BlockState pyra = ModBlocks.PYRA_OBSIDIAN.getDefaultState();
        BlockState ash = ModBlocks.ASH_CRUST.getDefaultState();
        BlockState soulMagma = ModBlocks.SOUL_MAGMA_CRYSTAL.getDefaultState();
        BlockState runestone = ModBlocks.RUNESTONE_BLOCK.getDefaultState();
        BlockState blackstone = Blocks.POLISHED_BLACKSTONE.getDefaultState();
        BlockState blackstoneBricks = Blocks.POLISHED_BLACKSTONE_BRICKS.getDefaultState();
        BlockState soulSoil = Blocks.SOUL_SOIL.getDefaultState();
        BlockState soulFire = Blocks.SOUL_FIRE.getDefaultState();
        BlockState portalCore = ModBlocks.PORTAL_CORE_BLOCK.getDefaultState();

        // Carve main vaulted interior + dome
        fill(world, x - 10, y + 1, z - 10, x + 10, y + 8, z + 10, air);
        fill(world, x - 8, y + 9, z - 8, x + 8, y + 11, z + 8, air);
        fill(world, x - 6, y + 12, z - 6, x + 6, y + 13, z + 6, air);

        // Stepped vaulted ceiling
        fill(world, x - 10, y + 8, z - 10, x + 10, y + 8, z + 10, pyra);
        fill(world, x - 7, y + 8, z - 7, x + 7, y + 8, z + 7, air);
        fill(world, x - 8, y + 11, z - 8, x + 8, y + 11, z + 8, pyra);
        fill(world, x - 5, y + 11, z - 5, x + 5, y + 11, z + 5, air);
        fill(world, x - 6, y + 13, z - 6, x + 6, y + 13, z + 6, pyra);
        fill(world, x - 1, y + 13, z - 1, x + 1, y + 13, z + 1, soulMagma);

        // Foundation + mosaic floor + glowing soul-magma cross
        fill(world, x - 10, y - 2, z - 10, x + 10, y - 1, z + 10, pyra);
        fill(world, x - 10, y, z - 10, x + 10, y, z + 10, pyra);
        fill(world, x - 8, y, z - 8, x + 8, y, z + 8, ash);
        fill(world, x - 5, y, z - 5, x + 5, y, z + 5, blackstone);
        fill(world, x - 8, y, z, x + 8, y, z, soulMagma);
        fill(world, x, y, z - 8, x, y, z + 8, soulMagma);

        // Outer walls
        fill(world, x - 10, y + 1, z - 10, x + 10, y + 7, z - 10, pyra);
        fill(world, x - 10, y + 1, z + 10, x + 10, y + 7, z + 10, pyra);
        fill(world, x - 10, y + 1, z - 10, x - 10, y + 7, z + 10, pyra);
        fill(world, x + 10, y + 1, z - 10, x + 10, y + 7, z + 10, pyra);

        // 4 open exit corridors (N/S/W/E)
        fill(world, x - 1, y + 1, z - 15, x + 1, y + 5, z - 9, air);
        fill(world, x - 1, y, z - 15, x + 1, y, z - 10, ash);
        fill(world, x - 1, y + 1, z + 9, x + 1, y + 5, z + 15, air);
        fill(world, x - 1, y, z + 10, x + 1, y, z + 15, ash);
        fill(world, x - 15, y + 1, z - 1, x - 9, y + 5, z + 1, air);
        fill(world, x - 15, y, z - 1, x - 10, y, z + 1, ash);
        fill(world, x + 9, y + 1, z - 1, x + 15, y + 5, z + 1, air);
        fill(world, x + 10, y, z - 1, x + 15, y, z + 1, ash);

        // 8 monumental pillars (4 outer + 4 inner)
        int[][] outerPillars = {{-7, -7}, {7, -7}, {-7, 7}, {7, 7}};
        for (int[] p : outerPillars) {
            fill(world, x + p[0], y + 1, z + p[1], x + p[0], y + 10, z + p[1], pyra);
            set(world, x + p[0], y + 4, z + p[1], soulMagma);
            set(world, x + p[0], y + 8, z + p[1], runestone);
        }
        int[][] innerPillars = {{-4, -4}, {4, -4}, {-4, 4}, {4, 4}};
        for (int[] p : innerPillars) {
            fill(world, x + p[0], y + 1, z + p[1], x + p[0], y + 12, z + p[1], runestone);
            set(world, x + p[0], y + 1, z + p[1], pyra);
            set(world, x + p[0], y + 6, z + p[1], soulMagma);
            set(world, x + p[0], y + 11, z + p[1], soulMagma);
        }
        // Upper arches connecting inner pillars
        fill(world, x - 4, y + 11, z - 4, x + 4, y + 11, z - 4, pyra);
        fill(world, x - 4, y + 11, z + 4, x + 4, y + 11, z + 4, pyra);
        fill(world, x - 4, y + 11, z - 4, x - 4, y + 11, z + 4, pyra);
        fill(world, x + 4, y + 11, z - 4, x + 4, y + 11, z + 4, pyra);

        // 4 blue soul-fire braziers
        int[][] braziers = {{-6, -2}, {6, -2}, {-6, 2}, {6, 2}};
        for (int[] b : braziers) {
            set(world, x + b[0], y + 1, z + b[1], blackstoneBricks);
            set(world, x + b[0], y + 2, z + b[1], soulSoil);
            set(world, x + b[0], y + 3, z + b[1], soulFire);
        }

        // Central altar & safe landing platform
        fill(world, x - 2, y + 1, z - 2, x + 2, y + 1, z + 2, blackstone);
        int[][] corners = {{-2, -2}, {2, -2}, {-2, 2}, {2, 2}};
        for (int[] c : corners) {
            set(world, x + c[0], y + 1, z + c[1], soulMagma);
        }
        set(world, x, y + 1, z, portalCore);
        fill(world, x - 2, y + 2, z - 2, x + 2, y + 6, z + 2, air);
    }

    // -------------------------------------------------------------------------
    // 2) Éter Celeste Sanctuary (aetheria:aether)
    // -------------------------------------------------------------------------
    public static void ensureAetherSanctuary(ServerWorld aether, RpgStateManager state) {
        BlockPos corePos = new BlockPos(AETHER_X, AETHER_Y, AETHER_Z);
        aether.getChunk(AETHER_X >> 4, AETHER_Z >> 4);
        if (state.isAetherSanctuaryBuilt() && aether.getBlockState(corePos).isOf(ModBlocks.PORTAL_CORE_BLOCK)) {
            return;
        }
        buildAetherSanctuary(aether, AETHER_X, AETHER_Y, AETHER_Z);
        state.setAetherSanctuaryBuilt(true);
    }

    private static void buildSkyIsland(ServerWorld world, int cx, int cy, int cz, int radius, int depth, BlockState top, BlockState rim) {
        BlockState air = Blocks.AIR.getDefaultState();
        BlockState aetherStone = ModBlocks.AETHER_STONE.getDefaultState();
        BlockState crystal = ModBlocks.AETHER_CRYSTAL_BLOCK.getDefaultState();

        fill(world, cx - radius, cy + 1, cz - radius, cx + radius, cy + 8, cz + radius, air);

        for (int d = depth; d >= 1; d--) {
            int r = Math.max(0, (int) Math.round(radius * (1.0 - (double) d / (depth + 1.1))));
            int y = cy - d;
            BlockState mat = (d == depth) ? crystal : aetherStone;
            fill(world, cx - r, y, cz - r, cx + r, y, cz + r, mat);
            if (r >= 2) {
                fill(world, cx - (r - 1), y, cz - r - 1, cx + (r - 1), y, cz + r + 1, aetherStone);
                fill(world, cx - r - 1, y, cz - (r - 1), cx + r + 1, y, cz + (r - 1), aetherStone);
            }
        }
        int r2 = Math.max(1, radius - 2);
        fill(world, cx - radius, cy, cz - r2, cx + radius, cy, cz + r2, rim);
        fill(world, cx - r2, cy, cz - radius, cx + r2, cy, cz + radius, rim);
        fill(world, cx - (radius - 1), cy, cz - (radius - 1), cx + (radius - 1), cy, cz + (radius - 1), top);
    }

    private static void buildArchedBridge(ServerWorld world, int x0, int z0, int x1, int z1, int baseY) {
        BlockState quartz = Blocks.QUARTZ_BLOCK.getDefaultState();
        BlockState glass = Blocks.CYAN_STAINED_GLASS.getDefaultState();
        BlockState crystal = ModBlocks.AETHER_CRYSTAL_BLOCK.getDefaultState();
        BlockState air = Blocks.AIR.getDefaultState();

        int steps = Math.max(Math.abs(x1 - x0), Math.abs(z1 - z0));
        boolean alongZ = Math.abs(z1 - z0) >= Math.abs(x1 - x0);
        for (int i = 0; i <= steps; i++) {
            double t = steps == 0 ? 0.0 : (double) i / steps;
            int arch = (int) Math.round(Math.sin(t * Math.PI) * 2.2);
            int bx = (int) Math.round(x0 + (x1 - x0) * t);
            int bz = (int) Math.round(z0 + (z1 - z0) * t);
            int by = baseY + arch;
            if (alongZ) {
                fill(world, bx - 1, by, bz, bx + 1, by, bz, quartz);
                set(world, bx, by, bz, glass);
                fill(world, bx - 1, by + 1, bz, bx + 1, by + 4, bz, air);
                if (i % 4 == 2) {
                    set(world, bx - 1, by + 1, bz, crystal);
                    set(world, bx + 1, by + 1, bz, crystal);
                }
            } else {
                fill(world, bx, by, bz - 1, bx, by, bz + 1, quartz);
                set(world, bx, by, bz, glass);
                fill(world, bx, by + 1, bz - 1, bx, by + 4, bz + 1, air);
                if (i % 4 == 2) {
                    set(world, bx, by + 1, bz - 1, crystal);
                    set(world, bx, by + 1, bz + 1, crystal);
                }
            }
        }
    }

    private static void buildAetherSanctuary(ServerWorld world, int x, int y, int z) {
        BlockState grass = Blocks.GRASS_BLOCK.getDefaultState();
        BlockState quartz = Blocks.QUARTZ_BLOCK.getDefaultState();
        BlockState glowstone = Blocks.GLOWSTONE.getDefaultState();
        BlockState oakLog = Blocks.OAK_LOG.getDefaultState();
        BlockState yellowGlass = Blocks.YELLOW_STAINED_GLASS.getDefaultState();
        BlockState aetherStone = ModBlocks.AETHER_STONE.getDefaultState();
        BlockState aetherOre = ModBlocks.AETHER_ORE.getDefaultState();
        BlockState ambarOre = ModBlocks.AMBAR_ORE.getDefaultState();
        BlockState crystal = ModBlocks.AETHER_CRYSTAL_BLOCK.getDefaultState();
        BlockState portalCore = ModBlocks.PORTAL_CORE_BLOCK.getDefaultState();

        // Island 1: Central Sanctuary
        buildSkyIsland(world, x, y, z, 9, 8, grass, aetherStone);
        fill(world, x - 5, y, z - 5, x + 5, y, z + 5, aetherStone);
        fill(world, x - 3, y, z - 3, x + 3, y, z + 3, quartz);
        set(world, x, y, z, portalCore);

        // 4 glowing crystal pillars
        int[][] pillars = {{-5, -5}, {5, -5}, {-5, 5}, {5, 5}};
        for (int[] p : pillars) {
            fill(world, x + p[0], y + 1, z + p[1], x + p[0], y + 4, z + p[1], quartz);
            set(world, x + p[0], y + 5, z + p[1], crystal);
            set(world, x + p[0], y + 6, z + p[1], glowstone);
        }

        // Giant Amber Crystal Tree
        int tx = x - 6;
        int tz = z;
        fill(world, tx, y + 1, tz, tx + 1, y + 6, tz + 1, oakLog);
        set(world, tx, y + 2, tz, ambarOre);
        set(world, tx + 1, y + 4, tz + 1, ambarOre);
        fill(world, tx - 2, y + 6, tz - 2, tx + 3, y + 7, tz + 3, yellowGlass);
        fill(world, tx - 1, y + 8, tz - 1, tx + 2, y + 9, tz + 2, yellowGlass);
        set(world, tx, y + 10, tz, crystal);
        set(world, tx + 1, y + 10, tz + 1, crystal);
        int[][] amberNodes = {{-2, 7, 0}, {3, 7, 1}, {0, 8, -1}, {1, 8, 2}, {0, 6, 3}};
        for (int[] n : amberNodes) {
            set(world, tx + n[0], y + n[1], tz + n[2], ambarOre);
        }
        set(world, tx, y + 7, tz, glowstone);
        set(world, tx + 1, y + 8, tz + 1, glowstone);

        // Island 2 (North): Celestial Mines + Arched Bridge
        buildSkyIsland(world, x, y + 1, z - 25, 6, 6, aetherStone, quartz);
        buildArchedBridge(world, x, z - 9, x, z - 19, y);
        int[][] oreNodes = {{-3, 1, -23}, {-2, 2, -25}, {2, 1, -26}, {3, 2, -24}, {0, 2, -27}, {-1, 1, -27}};
        for (int[] n : oreNodes) {
            set(world, x + n[0], y + n[1], z + n[2], aetherOre);
        }
        fill(world, x, y + 2, z - 25, x, y + 5, z - 25, crystal);

        // Island 3 (East): Amber Garden + Arched Bridge
        buildSkyIsland(world, x + 25, y + 1, z, 6, 6, grass, aetherStone);
        buildArchedBridge(world, x + 9, z, x + 19, z, y);
        int[][] gardenAmber = {{22, -3}, {27, -2}, {23, 3}, {27, 2}};
        for (int[] n : gardenAmber) {
            set(world, x + n[0], y + 2, z + n[1], ambarOre);
        }
        fill(world, x + 25, y + 2, z, x + 25, y + 4, z, oakLog);
        fill(world, x + 24, y + 5, z - 1, x + 26, y + 6, z + 1, yellowGlass);
        set(world, x + 25, y + 7, z, crystal);

        // Island 4 (South): Sentinel Coliseum + Arched Bridge
        buildSkyIsland(world, x, y, z + 27, 8, 7, aetherStone, quartz);
        buildArchedBridge(world, x, z + 9, x, z + 19, y);
        fill(world, x - 5, y, z + 22, x + 5, y, z + 32, quartz);
        fill(world, x - 3, y, z + 24, x + 3, y, z + 30, aetherStone);
        int[][] coliseumPillars = {{-6, 21}, {6, 21}, {-6, 33}, {6, 33}, {-7, 27}, {7, 27}};
        for (int[] p : coliseumPillars) {
            fill(world, x + p[0], y + 1, z + p[1], x + p[0], y + 5, z + p[1], quartz);
            set(world, x + p[0], y + 6, z + p[1], crystal);
        }
    }

    // -------------------------------------------------------------------------
    // 3) Abismo Estelar Star Citadel (aetheria:void_realm)
    // -------------------------------------------------------------------------
    public static void ensureVoidCitadel(ServerWorld voidWorld, RpgStateManager state) {
        BlockPos corePos = new BlockPos(VOID_X, VOID_Y, VOID_Z);
        voidWorld.getChunk(VOID_X >> 4, VOID_Z >> 4);
        if (state.isVoidCitadelBuilt() && voidWorld.getBlockState(corePos).isOf(ModBlocks.PORTAL_CORE_BLOCK)) {
            return;
        }
        buildVoidCitadel(voidWorld, VOID_X, VOID_Y, VOID_Z);
        state.setVoidCitadelBuilt(true);
    }

    private static void buildVoidCitadel(ServerWorld world, int x, int y, int z) {
        BlockState air = Blocks.AIR.getDefaultState();
        BlockState obsidian = Blocks.OBSIDIAN.getDefaultState();
        BlockState crying = Blocks.CRYING_OBSIDIAN.getDefaultState();
        BlockState endBricks = Blocks.END_STONE_BRICKS.getDefaultState();
        BlockState purpur = Blocks.PURPUR_BLOCK.getDefaultState();
        BlockState amethyst = Blocks.AMETHYST_BLOCK.getDefaultState();
        BlockState soulLantern = Blocks.SOUL_LANTERN.getDefaultState();
        BlockState runestone = ModBlocks.RUNESTONE_BLOCK.getDefaultState();
        BlockState portalCore = ModBlocks.PORTAL_CORE_BLOCK.getDefaultState();

        // Clear sky above citadel
        fill(world, x - 11, y + 1, z - 11, x + 11, y + 10, z + 11, air);

        // Stepped keel
        fill(world, x - 4, y - 3, z - 4, x + 4, y - 3, z + 4, obsidian);
        fill(world, x - 7, y - 2, z - 7, x + 7, y - 2, z + 7, crying);
        fill(world, x - 9, y - 1, z - 9, x + 9, y - 1, z + 9, obsidian);

        // Octagonal Central Boss Arena
        fill(world, x - 10, y, z - 7, x + 10, y, z + 7, obsidian);
        fill(world, x - 7, y, z - 10, x + 7, y, z + 10, obsidian);
        fill(world, x - 8, y, z - 8, x + 8, y, z + 8, endBricks);
        fill(world, x - 5, y, z - 5, x + 5, y, z + 5, purpur);
        fill(world, x - 3, y, z - 3, x + 3, y, z + 3, endBricks);
        fill(world, x - 8, y, z, x + 8, y, z, crying);
        fill(world, x, y, z - 8, x, y, z + 8, crying);
        int[][] amethystSpots = {{-4, -4}, {4, -4}, {-4, 4}, {4, 4}};
        for (int[] a : amethystSpots) {
            set(world, x + a[0], y, z + a[1], amethyst);
        }
        set(world, x, y, z, portalCore);

        // 4 inner runestone monoliths
        int[][] monoliths = {{-6, -6}, {6, -6}, {-6, 6}, {6, 6}};
        for (int[] m : monoliths) {
            fill(world, x + m[0], y + 1, z + m[1], x + m[0], y + 6, z + m[1], runestone);
            set(world, x + m[0], y + 1, z + m[1], obsidian);
            set(world, x + m[0], y + 4, z + m[1], amethyst);
            set(world, x + m[0], y + 7, z + m[1], crying);
            set(world, x + m[0], y + 8, z + m[1], soulLantern);
        }

        // 4 outer star bastions + connecting arms
        int[][] arms = {{0, -1}, {0, 1}, {1, 0}, {-1, 0}};
        for (int[] arm : arms) {
            int dx = arm[0];
            int dz = arm[1];
            if (dz != 0) {
                int zA = Math.min(z + dz * 10, z + dz * 14);
                int zB = Math.max(z + dz * 10, z + dz * 14);
                fill(world, x - 2, y - 1, zA, x + 2, y, zB, obsidian);
                fill(world, x - 1, y, zA, x + 1, y, zB, purpur);
                fill(world, x, y, zA, x, y, zB, crying);
                fill(world, x - 2, y + 1, zA, x + 2, y + 6, zB, air);
            } else {
                int xA = Math.min(x + dx * 10, x + dx * 14);
                int xB = Math.max(x + dx * 10, x + dx * 14);
                fill(world, xA, y - 1, z - 2, xB, y, z + 2, obsidian);
                fill(world, xA, y, z - 1, xB, y, z + 1, purpur);
                fill(world, xA, y, z, xB, y, z, crying);
                fill(world, xA, y + 1, z - 2, xB, y + 6, z + 2, air);
            }
            int bx = x + dx * 17;
            int bz = z + dz * 17;
            fill(world, bx - 4, y + 1, bz - 4, bx + 4, y + 9, bz + 4, air);
            fill(world, bx - 3, y - 1, bz - 3, bx + 3, y, bz + 3, obsidian);
            fill(world, bx - 2, y, bz - 2, bx + 2, y, bz + 2, endBricks);
            set(world, bx + dx * 4, y, bz + dz * 4, crying);
            set(world, bx + dx * 4, y + 1, bz + dz * 4, amethyst);
            fill(world, bx, y + 1, bz, bx, y + 5, bz, purpur);
            set(world, bx, y + 6, bz, amethyst);
            set(world, bx, y + 7, bz, soulLantern);
            int[][] bastionCorners = {{-3, -3}, {3, -3}, {-3, 3}, {3, 3}};
            for (int[] c : bastionCorners) {
                set(world, bx + c[0], y + 1, bz + c[1], crying);
                set(world, bx + c[0], y + 2, bz + c[1], soulLantern);
            }
        }
    }

    // -------------------------------------------------------------------------
    // Block placement helpers
    // -------------------------------------------------------------------------
    private static void fill(ServerWorld world, int x1, int y1, int z1, int x2, int y2, int z2, BlockState state) {
        int minX = Math.min(x1, x2);
        int maxX = Math.max(x1, x2);
        int minY = Math.max(world.getBottomY(), Math.min(y1, y2));
        int maxY = Math.min(world.getTopYInclusive(), Math.max(y1, y2));
        int minZ = Math.min(z1, z2);
        int maxZ = Math.max(z1, z2);
        BlockPos.Mutable pos = new BlockPos.Mutable();
        for (int bx = minX; bx <= maxX; bx++) {
            for (int bz = minZ; bz <= maxZ; bz++) {
                for (int by = minY; by <= maxY; by++) {
                    pos.set(bx, by, bz);
                    world.setBlockState(pos, state, Block.NOTIFY_LISTENERS);
                }
            }
        }
    }

    private static void set(ServerWorld world, int x, int y, int z, BlockState state) {
        if (y < world.getBottomY() || y > world.getTopYInclusive()) {
            return;
        }
        world.setBlockState(new BlockPos(x, y, z), state, Block.NOTIFY_LISTENERS);
    }
}
