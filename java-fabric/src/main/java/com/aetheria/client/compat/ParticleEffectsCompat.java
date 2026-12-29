package com.aetheria.client.compat;

import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.world.ClientWorld;
import net.minecraft.particle.ParticleEffect;
import net.minecraft.particle.ParticleTypes;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.util.concurrent.ThreadLocalRandom;

/**
 * Integração segura com ParticleEffects 1.4.0 (modid: "particle_effects") + bursts
 * elementais client-side em acertos de combate e magias do Aetheria RPG.
 */
public final class ParticleEffectsCompat {

    private static final Logger LOGGER = LoggerFactory.getLogger("AetheriaParticleEffectsCompat");
    private static final String MOD_ID = "particle_effects";
    private static final boolean LOADED = FabricLoader.getInstance().isModLoaded(MOD_ID);

    private ParticleEffectsCompat() {
    }

    public static boolean isLoaded() {
        return LOADED;
    }

    public static void init() {
        if (LOADED) {
            String version = FabricLoader.getInstance()
                    .getModContainer(MOD_ID)
                    .map(c -> c.getMetadata().getVersion().getFriendlyString())
                    .orElse("1.4.0");
            LOGGER.info("[Aetheria] ParticleEffects {} detectado — bursts elementais e partículas de habilidades ampliados.", version);
        }
    }

    /**
     * Dispara um burst compacto de partículas elementais na posição do impacto.
     *
     * @param client      instância do cliente
     * @param x           coordenada X do impacto
     * @param y           coordenada Y do impacto
     * @param z           coordenada Z do impacto
     * @param elementKind 0=PHYSICAL, 1=ARCANE/FROST, 2=FIRE, 3=SHADOW/VOID, 4=HOLY/LIGHTNING, 5=NATURE/POISON
     * @param crit        true se acerto crítico
     */
    public static void spawnHitBurst(
            MinecraftClient client,
            double x,
            double y,
            double z,
            byte elementKind,
            boolean crit
    ) {
        if (client == null || client.world == null) {
            return;
        }
        ClientWorld world = client.world;
        ThreadLocalRandom rng = ThreadLocalRandom.current();

        ParticleEffect primary = switch (elementKind) {
            case 1 -> ParticleTypes.ENCHANTED_HIT;
            case 2 -> ParticleTypes.FLAME;
            case 3 -> ParticleTypes.WITCH;
            case 4 -> ParticleTypes.ELECTRIC_SPARK;
            case 5 -> ParticleTypes.HAPPY_VILLAGER;
            default -> ParticleTypes.CRIT;
        };

        ParticleEffect secondary = switch (elementKind) {
            case 1 -> ParticleTypes.SNOWFLAKE;
            case 2 -> crit ? ParticleTypes.SOUL_FIRE_FLAME : ParticleTypes.SMALL_FLAME;
            case 3 -> ParticleTypes.PORTAL;
            case 4 -> ParticleTypes.END_ROD;
            case 5 -> ParticleTypes.GLOW;
            default -> crit ? ParticleTypes.ENCHANTED_HIT : ParticleTypes.DAMAGE_INDICATOR;
        };

        int count = crit ? (LOADED ? 12 : 9) : (LOADED ? 7 : 5);
        for (int i = 0; i < count; i++) {
            double ox = (rng.nextDouble() - 0.5) * 0.55;
            double oy = (rng.nextDouble() - 0.3) * 0.55;
            double oz = (rng.nextDouble() - 0.5) * 0.55;
            double vx = (rng.nextDouble() - 0.5) * 0.22;
            double vy = 0.06 + rng.nextDouble() * 0.18;
            double vz = (rng.nextDouble() - 0.5) * 0.22;
            ParticleEffect type = (i % 3 == 0) ? secondary : primary;
            world.addParticle(type, x + ox, y + oy, z + oz, vx, vy, vz);
        }

        if (crit && elementKind == 4) {
            world.addParticle(ParticleTypes.TOTEM_OF_UNDYING, x, y + 0.25, z, 0.0, 0.14, 0.0);
        }
    }
}
