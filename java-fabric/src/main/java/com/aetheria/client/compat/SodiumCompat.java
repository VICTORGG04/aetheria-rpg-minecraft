package com.aetheria.client.compat;

import net.fabricmc.loader.api.FabricLoader;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Integração leve e segura com Sodium 0.6.13 (modid: "sodium").
 * Evita referências rígidas a classes internas do Sodium para máxima compatibilidade.
 */
public final class SodiumCompat {

    private static final Logger LOGGER = LoggerFactory.getLogger("AetheriaSodiumCompat");
    private static final String MOD_ID = "sodium";
    private static final boolean LOADED = FabricLoader.getInstance().isModLoaded(MOD_ID);

    private SodiumCompat() {
    }

    public static boolean isLoaded() {
        return LOADED;
    }

    public static void init() {
        if (!LOADED) {
            return;
        }
        String version = FabricLoader.getInstance()
                .getModContainer(MOD_ID)
                .map(c -> c.getMetadata().getVersion().getFriendlyString())
                .orElse("0.6.x");
        LOGGER.info("[Aetheria] Sodium {} detectado — texturas Ultra-HD 64x64/256x128 mipmap-clean e HUD RPG ativos.", version);
    }
}
