package com.aetheria.client.compat;

import dev.kosmx.playerAnim.api.IPlayable;
import dev.kosmx.playerAnim.api.firstPerson.FirstPersonConfiguration;
import dev.kosmx.playerAnim.api.firstPerson.FirstPersonMode;
import dev.kosmx.playerAnim.api.layered.IActualAnimation;
import dev.kosmx.playerAnim.api.layered.IAnimation;
import dev.kosmx.playerAnim.api.layered.ModifierLayer;
import dev.kosmx.playerAnim.api.layered.modifier.AbstractFadeModifier;
import dev.kosmx.playerAnim.core.util.Ease;
import dev.kosmx.playerAnim.minecraftApi.PlayerAnimationAccess;
import dev.kosmx.playerAnim.minecraftApi.PlayerAnimationFactory;
import dev.kosmx.playerAnim.minecraftApi.PlayerAnimationRegistry;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.util.Identifier;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Integração opcional e segura com PlayerAnimator 2.0.5 (modid: "playeranimator").
 * Todas as referências às classes do PlayerAnimator ficam isoladas em {@link Impl}
 * para nunca causar NoClassDefFoundError caso o mod opcional seja removido.
 */
public final class PlayerAnimatorCompat {

    private static final Logger LOGGER = LoggerFactory.getLogger("AetheriaPlayerAnimCompat");
    private static final String MOD_ID = "playeranimator";
    private static final Identifier LAYER_ID = Identifier.of("aetheria", "animation");
    private static final int LAYER_PRIORITY = 42;

    private static final boolean LOADED = FabricLoader.getInstance().isModLoaded(MOD_ID);
    private static boolean registered = false;

    private PlayerAnimatorCompat() {
    }

    public static boolean isLoaded() {
        return LOADED;
    }

    public static void register() {
        if (!LOADED || registered) {
            return;
        }
        try {
            Impl.register();
            registered = true;
            LOGGER.info("[Aetheria] PlayerAnimator 2.0.5 detectado — 12 animações de combate e magias ativadas.");
        } catch (Throwable t) {
            LOGGER.warn("[Aetheria] Falha ao inicializar camada PlayerAnimator (fallback silencioso): {}", t.getMessage());
        }
    }

    public static void play(AbstractClientPlayerEntity player, String animId) {
        if (!LOADED || !registered || player == null || animId == null || animId.isBlank()) {
            return;
        }
        try {
            Impl.play(player, animId);
        } catch (Throwable t) {
            LOGGER.debug("[Aetheria] Ignorando erro ao reproduzir animação '{}': {}", animId, t.getMessage());
        }
    }

    private static final class Impl {
        private Impl() {
        }

        static void register() {
            PlayerAnimationFactory.ANIMATION_DATA_FACTORY.registerFactory(
                    LAYER_ID,
                    LAYER_PRIORITY,
                    player -> new ModifierLayer<>()
            );
        }

        @SuppressWarnings("unchecked")
        static void play(AbstractClientPlayerEntity player, String animId) {
            PlayerAnimationAccess.PlayerAssociatedAnimationData data =
                    PlayerAnimationAccess.getPlayerAssociatedData(player);
            if (data == null) {
                return;
            }
            IAnimation rawLayer = data.get(LAYER_ID);
            if (!(rawLayer instanceof ModifierLayer<?>)) {
                return;
            }
            ModifierLayer<IAnimation> layer = (ModifierLayer<IAnimation>) rawLayer;
            IPlayable playable = PlayerAnimationRegistry.getAnimation(Identifier.of("aetheria", animId));
            if (playable == null) {
                return;
            }
            IActualAnimation<?> anim = playable.playAnimation();
            if (anim == null) {
                return;
            }
            anim.setFirstPersonMode(FirstPersonMode.THIRD_PERSON_MODEL);
            anim.setFirstPersonConfiguration(new FirstPersonConfiguration(true, true, true, true));
            layer.replaceAnimationWithFade(AbstractFadeModifier.standardFadeIn(4, Ease.INOUTSINE), anim);
        }
    }
}
