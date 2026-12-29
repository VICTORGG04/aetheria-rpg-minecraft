package com.aetheria.client.compat;

import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.entity.LivingEntity;
import org.polyfrost.damagetint.client.utils.DamageVariant;
import org.polyfrost.damagetint.client.utils.DamageVariantHolder;
import org.polyfrost.damagetint.client.utils.DamageVariantTracker;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Integração opcional e segura com DamageTint 3.7.4 (modid: "damagetint").
 * Isola imports externos em {@link Impl} para funcionar sem crash caso o mod não esteja instalado.
 */
public final class DamageTintCompat {

    private static final Logger LOGGER = LoggerFactory.getLogger("AetheriaDamageTintCompat");
    private static final String MOD_ID = "damagetint";
    private static final boolean LOADED = FabricLoader.getInstance().isModLoaded(MOD_ID);

    private DamageTintCompat() {
    }

    public static boolean isLoaded() {
        return LOADED;
    }

    public static void init() {
        if (LOADED) {
            LOGGER.info("[Aetheria] DamageTint 3.7.4 detectado — variantes de tint elemental/crítico sincronizadas.");
        }
    }

    /**
     * Registra variante visual de dano (MELEE, MAGIC, EXPLOSION, CRIT) no alvo atingido.
     *
     * @param target      entidade atingida no cliente
     * @param elementKind 0=PHYSICAL, 1=ARCANE/FROST, 2=FIRE, 3=SHADOW/VOID, 4=HOLY/LIGHTNING, 5=NATURE/POISON
     * @param crit        true se foi acerto crítico
     */
    public static void onHit(LivingEntity target, byte elementKind, boolean crit) {
        if (!LOADED || target == null) {
            return;
        }
        try {
            Impl.applyTint(target, elementKind, crit);
        } catch (Throwable t) {
            LOGGER.debug("[Aetheria] Falha ao aplicar DamageTint (ignorado): {}", t.getMessage());
        }
    }

    private static final class Impl {
        private Impl() {
        }

        static void applyTint(LivingEntity target, byte elementKind, boolean crit) {
            if (crit) {
                DamageVariantTracker.recordCrit(target);
            }
            if (target instanceof DamageVariantHolder holder) {
                DamageVariant variant;
                if (crit) {
                    variant = DamageVariant.CRIT;
                } else if (elementKind == 2) {
                    variant = DamageVariant.EXPLOSION;
                } else if (elementKind == 1 || elementKind == 3 || elementKind == 4 || elementKind == 5) {
                    variant = DamageVariant.MAGIC;
                } else {
                    variant = DamageVariant.MELEE;
                }
                holder.damageTint$setVariant(variant);
            }
        }
    }
}
