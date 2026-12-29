package com.aetheria.network;

import com.aetheria.registry.BackpackItems;
import com.aetheria.rpg.PlayerRpgData;
import com.aetheria.rpg.RpgEvents;
import com.aetheria.world.DimensionArchitect;
import net.fabricmc.fabric.api.networking.v1.PayloadTypeRegistry;
import net.fabricmc.fabric.api.networking.v1.PlayerLookup;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.entity.LivingEntity;
import net.minecraft.server.network.ServerPlayerEntity;

import java.util.HashSet;
import java.util.Set;
import java.util.UUID;

public final class ModNetworking {

    private ModNetworking() {
    }

    public static void registerServer() {
        PayloadTypeRegistry.playC2S().register(CastSkillPayload.ID, CastSkillPayload.CODEC);
        PayloadTypeRegistry.playC2S().register(EquipSkillPayload.ID, EquipSkillPayload.CODEC);
        PayloadTypeRegistry.playC2S().register(SelectClassPayload.ID, SelectClassPayload.CODEC);
        PayloadTypeRegistry.playC2S().register(TravelRealmPayload.ID, TravelRealmPayload.CODEC);
        PayloadTypeRegistry.playC2S().register(SkillTreeActionPayload.ID, SkillTreeActionPayload.CODEC);
        PayloadTypeRegistry.playC2S().register(OpenBackpackPayload.ID, OpenBackpackPayload.CODEC);

        PayloadTypeRegistry.playS2C().register(SyncRpgHudPayload.ID, SyncRpgHudPayload.CODEC);
        PayloadTypeRegistry.playS2C().register(PlayPlayerAnimPayload.ID, PlayPlayerAnimPayload.CODEC);
        PayloadTypeRegistry.playS2C().register(HitDamagePayload.ID, HitDamagePayload.CODEC);

        ServerPlayNetworking.registerGlobalReceiver(CastSkillPayload.ID, (payload, ctx) -> {
            int slot = payload.slot();
            ServerPlayerEntity player = ctx.player();
            ctx.server().execute(() -> RpgEvents.handleCastSkill(player, slot));
        });

        ServerPlayNetworking.registerGlobalReceiver(EquipSkillPayload.ID, (payload, ctx) -> {
            int slot = payload.slot();
            String skillId = payload.skillId();
            ServerPlayerEntity player = ctx.player();
            ctx.server().execute(() -> RpgEvents.handleEquipSkill(player, slot, skillId));
        });

        ServerPlayNetworking.registerGlobalReceiver(SelectClassPayload.ID, (payload, ctx) -> {
            String slug = payload.classSlug();
            ServerPlayerEntity player = ctx.player();
            ctx.server().execute(() -> RpgEvents.handleSelectClass(player, slug));
        });

        ServerPlayNetworking.registerGlobalReceiver(TravelRealmPayload.ID, (payload, ctx) -> {
            String realm = payload.realm();
            ServerPlayerEntity player = ctx.player();
            ctx.server().execute(() -> DimensionArchitect.safeTeleportByName(player, realm));
        });

        ServerPlayNetworking.registerGlobalReceiver(SkillTreeActionPayload.ID, (payload, ctx) -> {
            String action = payload.action();
            String nodeId = payload.nodeId();
            ServerPlayerEntity player = ctx.player();
            ctx.server().execute(() -> RpgEvents.handleSkillTreeAction(player, action, nodeId));
        });

        ServerPlayNetworking.registerGlobalReceiver(OpenBackpackPayload.ID, (payload, ctx) -> {
            ServerPlayerEntity player = ctx.player();
            ctx.server().execute(() -> BackpackItems.openFirstBackpack(player));
        });
    }

    public static void sendHudSync(ServerPlayerEntity player, PlayerRpgData data, String realmName) {
        if (player == null || data == null) {
            return;
        }
        if (!ServerPlayNetworking.canSend(player, SyncRpgHudPayload.ID)) {
            return;
        }
        data.ensureValidSkills();
        SyncRpgHudPayload payload = new SyncRpgHudPayload(
                data.classSlug,
                data.level,
                data.xp,
                data.nextXp(),
                data.mana,
                data.maxMana,
                data.cd1Ticks,
                data.cd2Ticks,
                data.cd3Ticks,
                realmName,
                data.skill1Id,
                data.skill2Id,
                data.skill3Id,
                data.unspentSkillPoints(),
                data.encodedTreeRanks == null ? "" : data.encodedTreeRanks
        );
        ServerPlayNetworking.send(player, payload);
    }

    public static void broadcastPlayerAnim(ServerPlayerEntity player, String animId) {
        if (player == null || animId == null || animId.isBlank()) {
            return;
        }
        PlayPlayerAnimPayload payload = new PlayPlayerAnimPayload(player.getUuid(), animId);
        Set<UUID> sent = new HashSet<>();
        if (ServerPlayNetworking.canSend(player, PlayPlayerAnimPayload.ID)) {
            ServerPlayNetworking.send(player, payload);
            sent.add(player.getUuid());
        }
        for (ServerPlayerEntity viewer : PlayerLookup.tracking(player)) {
            if (sent.add(viewer.getUuid()) && ServerPlayNetworking.canSend(viewer, PlayPlayerAnimPayload.ID)) {
                ServerPlayNetworking.send(viewer, payload);
            }
        }
    }

    public static void broadcastHitDamage(
            LivingEntity target,
            ServerPlayerEntity attacker,
            float damage,
            byte elementKind,
            boolean crit
    ) {
        if (target == null || damage <= 0.05f) {
            return;
        }
        double x = target.getX();
        double y = target.getY() + Math.max(0.6, target.getHeight() * 0.78);
        double z = target.getZ();
        HitDamagePayload payload = new HitDamagePayload(target.getId(), x, y, z, damage, elementKind, crit);

        Set<UUID> sent = new HashSet<>();
        if (attacker != null && ServerPlayNetworking.canSend(attacker, HitDamagePayload.ID)) {
            ServerPlayNetworking.send(attacker, payload);
            sent.add(attacker.getUuid());
        }
        for (ServerPlayerEntity viewer : PlayerLookup.tracking(target)) {
            if (sent.add(viewer.getUuid()) && ServerPlayNetworking.canSend(viewer, HitDamagePayload.ID)) {
                ServerPlayNetworking.send(viewer, payload);
            }
        }
        if (target instanceof ServerPlayerEntity targetPlayer
                && sent.add(targetPlayer.getUuid())
                && ServerPlayNetworking.canSend(targetPlayer, HitDamagePayload.ID)) {
            ServerPlayNetworking.send(targetPlayer, payload);
        }
    }
}
