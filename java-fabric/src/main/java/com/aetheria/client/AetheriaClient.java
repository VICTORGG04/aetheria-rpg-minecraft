package com.aetheria.client;

import com.aetheria.client.compat.DamageTintCompat;
import com.aetheria.client.compat.ParticleEffectsCompat;
import com.aetheria.client.compat.PlayerAnimatorCompat;
import com.aetheria.client.compat.SodiumCompat;
import com.aetheria.client.hud.AetheriaHudOverlay;
import com.aetheria.client.hud.HitDamageOverlay;
import com.aetheria.client.keybind.ModKeybindings;
import com.aetheria.client.render.ModEntityRenderers;
import com.aetheria.client.screen.RpgMenuScreen;
import com.aetheria.client.screen.SkillTreeScreen;
import com.aetheria.network.CastSkillPayload;
import com.aetheria.network.ClientHudDataHolder;
import com.aetheria.network.EquipSkillPayload;
import com.aetheria.network.HitDamagePayload;
import com.aetheria.network.OpenBackpackPayload;
import com.aetheria.network.PlayPlayerAnimPayload;
import com.aetheria.network.SelectClassPayload;
import com.aetheria.network.SkillTreeActionPayload;
import com.aetheria.network.SyncRpgHudPayload;
import com.aetheria.network.TravelRealmPayload;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayConnectionEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.client.network.ClientPlayerEntity;
import net.minecraft.entity.Entity;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.item.ItemStack;
import net.minecraft.registry.Registries;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;

import java.util.UUID;

/**
 * Entrypoint client do Aetheria RPG v4.3 — Minecraft Java Edition 1.21.4 (Fabric).
 * Registra renderers 3D, compatibilidades opcionais (PlayerAnimator, DamageTint, Sodium,
 * ParticleEffects), keybindings, HUD RPG, Hit-Damage overlay e tela da Árvore de Talentos.
 */
public class AetheriaClient implements ClientModInitializer {

    public static final Identifier QUICK_CAST_1_ID = Identifier.of("aetheria", "quick_cast_1");
    public static final Identifier QUICK_CAST_2_ID = Identifier.of("aetheria", "quick_cast_2");

    private int lastWeaponSlot = 0;
    private int quickCastDebounceTicks = 0;

    @Override
    public void onInitializeClient() {
        ModEntityRenderers.registerClient();
        ModKeybindings.register();
        AetheriaHudOverlay.register();
        HitDamageOverlay.register();

        // Compatibilidades opcionais (guardadas por FabricLoader.isModLoaded + Impl isolado)
        PlayerAnimatorCompat.register();
        DamageTintCompat.init();
        SodiumCompat.init();
        ParticleEffectsCompat.init();

        ClientPlayNetworking.registerGlobalReceiver(
                SyncRpgHudPayload.ID,
                (payload, ctx) -> ctx.client().execute(() -> ClientHudDataHolder.update(payload))
        );

        ClientPlayNetworking.registerGlobalReceiver(
                PlayPlayerAnimPayload.ID,
                (payload, ctx) -> ctx.client().execute(() -> handlePlayPlayerAnim(ctx.client(), payload))
        );

        ClientPlayNetworking.registerGlobalReceiver(
                HitDamagePayload.ID,
                (payload, ctx) -> ctx.client().execute(() -> handleHitDamage(ctx.client(), payload))
        );

        ClientPlayConnectionEvents.DISCONNECT.register((handler, client) -> {
            ClientHudDataHolder.reset();
            HitDamageOverlay.clear();
        });

        ClientTickEvents.END_CLIENT_TICK.register(this::onEndClientTick);
    }

    private static void handlePlayPlayerAnim(MinecraftClient client, PlayPlayerAnimPayload payload) {
        if (client == null || client.world == null || payload == null) {
            return;
        }
        UUID targetUuid = payload.playerUuid();
        if (targetUuid == null) {
            return;
        }
        for (AbstractClientPlayerEntity p : client.world.getPlayers()) {
            if (targetUuid.equals(p.getUuid())) {
                PlayerAnimatorCompat.play(p, payload.animId());
                break;
            }
        }
    }

    private static void handleHitDamage(MinecraftClient client, HitDamagePayload payload) {
        if (client == null || client.world == null || payload == null) {
            return;
        }
        HitDamageOverlay.spawn(
                payload.x(),
                payload.y(),
                payload.z(),
                payload.damage(),
                payload.elementKind(),
                payload.crit()
        );
        Entity entity = client.world.getEntityById(payload.entityId());
        if (entity instanceof LivingEntity living) {
            DamageTintCompat.onHit(living, payload.elementKind(), payload.crit());
        }
        ParticleEffectsCompat.spawnHitBurst(
                client,
                payload.x(),
                payload.y(),
                payload.z(),
                payload.elementKind(),
                payload.crit()
        );
    }

    private void onEndClientTick(MinecraftClient client) {
        if (this.quickCastDebounceTicks > 0) {
            this.quickCastDebounceTicks--;
        }

        ClientPlayerEntity player = client.player;
        if (player == null) {
            return;
        }

        // Atalhos de teclado
        while (ModKeybindings.SKILL_1.wasPressed()) {
            sendCastSkill(1);
        }
        while (ModKeybindings.SKILL_2.wasPressed()) {
            sendCastSkill(2);
        }
        while (ModKeybindings.SKILL_3.wasPressed()) {
            sendCastSkill(3);
        }
        while (ModKeybindings.RPG_MENU.wasPressed()) {
            if (client.currentScreen == null) {
                client.setScreen(new RpgMenuScreen());
            }
        }
        while (ModKeybindings.SKILL_TREE.wasPressed()) {
            if (client.currentScreen == null) {
                client.setScreen(new SkillTreeScreen());
            }
        }
        while (ModKeybindings.HUD_MODE.wasPressed()) {
            AetheriaHudOverlay.HudMode next = AetheriaHudOverlay.cycleMode();
            player.sendMessage(
                    Text.literal("§6[Aetheria]§r HUD: §e" + AetheriaHudOverlay.getModeDisplayName(next)),
                    true
            );
        }
        while (ModKeybindings.OPEN_BACKPACK.wasPressed()) {
            if (client.currentScreen == null) {
                sendOpenBackpack();
            }
        }

        // Hotbar Quick-Cast snap-back: mantém a arma equipada ao disparar aetheria:quick_cast_1/2
        PlayerInventory inventory = player.getInventory();
        int selected = inventory.selectedSlot;
        int quickSlot = getQuickCastSlotNumber(inventory.getStack(selected));

        if (quickSlot > 0) {
            int safeSlot = resolveSafeWeaponSlot(inventory, this.lastWeaponSlot);
            inventory.selectedSlot = safeSlot;

            if (this.quickCastDebounceTicks <= 0) {
                sendCastSkill(quickSlot);
                this.quickCastDebounceTicks = 4;
            }
        } else if (selected >= 0 && selected < 9) {
            this.lastWeaponSlot = selected;
        }
    }

    private static int getQuickCastSlotNumber(ItemStack stack) {
        if (stack == null || stack.isEmpty()) {
            return 0;
        }
        Identifier id = Registries.ITEM.getId(stack.getItem());
        if (QUICK_CAST_1_ID.equals(id)) {
            return 1;
        }
        if (QUICK_CAST_2_ID.equals(id)) {
            return 2;
        }
        return 0;
    }

    private static int resolveSafeWeaponSlot(PlayerInventory inventory, int preferredSlot) {
        if (preferredSlot >= 0 && preferredSlot < 9
                && getQuickCastSlotNumber(inventory.getStack(preferredSlot)) == 0) {
            return preferredSlot;
        }
        for (int i = 0; i < 9; i++) {
            if (getQuickCastSlotNumber(inventory.getStack(i)) == 0) {
                return i;
            }
        }
        return 0;
    }

    public static void sendCastSkill(int slot) {
        if (ClientPlayNetworking.canSend(CastSkillPayload.ID)) {
            ClientPlayNetworking.send(new CastSkillPayload(slot));
        }
    }

    public static void sendEquipSkill(int slot, String skillId) {
        if (ClientPlayNetworking.canSend(EquipSkillPayload.ID)) {
            ClientPlayNetworking.send(new EquipSkillPayload(slot, skillId));
        }
    }

    public static void sendSkillTreeAction(String action, String nodeId) {
        if (ClientPlayNetworking.canSend(SkillTreeActionPayload.ID)) {
            ClientPlayNetworking.send(new SkillTreeActionPayload(action, nodeId != null ? nodeId : ""));
        }
    }

    public static void sendSelectClass(String classSlug) {
        if (ClientPlayNetworking.canSend(SelectClassPayload.ID)) {
            ClientPlayNetworking.send(new SelectClassPayload(classSlug));
        }
    }

    public static void sendTravelRealm(String realm) {
        if (ClientPlayNetworking.canSend(TravelRealmPayload.ID)) {
            ClientPlayNetworking.send(new TravelRealmPayload(realm));
        }
    }

    public static void sendOpenBackpack() {
        if (ClientPlayNetworking.canSend(OpenBackpackPayload.ID)) {
            ClientPlayNetworking.send(OpenBackpackPayload.INSTANCE);
        }
    }
}
