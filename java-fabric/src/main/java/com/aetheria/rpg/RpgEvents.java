package com.aetheria.rpg;

import com.aetheria.AetheriaMod;
import com.aetheria.entity.ModEntities;
import com.aetheria.network.HitDamagePayload;
import com.aetheria.network.ModNetworking;
import com.aetheria.registry.BackpackItems;
import com.aetheria.registry.ModItems;
import com.aetheria.world.DimensionArchitect;
import net.fabricmc.fabric.api.entity.event.v1.ServerEntityCombatEvents;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.entity.Entity;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.ItemEntity;
import net.minecraft.entity.LightningEntity;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.SpawnReason;
import net.minecraft.entity.attribute.EntityAttribute;
import net.minecraft.entity.attribute.EntityAttributeInstance;
import net.minecraft.entity.attribute.EntityAttributeModifier;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.entity.projectile.ArrowEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.particle.ParticleEffect;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.registry.Registries;
import net.minecraft.registry.entry.RegistryEntry;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Box;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;

public final class RpgEvents {

    private static final Map<UUID, ActiveRift> ACTIVE_RIFTS = new HashMap<>();
    private static int tickCounter = 0;

    private static final Identifier MOD_TITAN_BLOOD = AetheriaMod.id("tree_titan_blood");
    private static final Identifier MOD_ADAMANT_ARMOR = AetheriaMod.id("tree_adamant_armor");
    private static final Identifier MOD_ADAMANT_TOUGHNESS = AetheriaMod.id("tree_adamant_toughness");
    private static final Identifier MOD_DEVASTATING_KB = AetheriaMod.id("tree_devastating_kb");
    private static final Identifier MOD_BATTLE_FRENZY = AetheriaMod.id("tree_battle_frenzy");
    private static final Identifier MOD_WIND_STEPS = AetheriaMod.id("tree_wind_steps");
    private static final Identifier MOD_REALM_FALL = AetheriaMod.id("tree_realm_fall");

    private static final List<String> STARTER_RELICS = List.of(
            "class_scroll",
            "ability_amulet",
            "dimensional_compass",
            "runic_hammer",
            "rift_crystal",
            "aetheria_map",
            "aetheria_guide",
            "animator_orb"
    );

    private RpgEvents() {
    }

    public static void register() {
        ServerPlayConnectionEvents.JOIN.register((handler, sender, server) -> {
            ServerPlayerEntity player = handler.getPlayer();
            server.execute(() -> onPlayerJoin(server, player));
        });

        ServerPlayerEvents.AFTER_RESPAWN.register((oldPlayer, newPlayer, alive) -> {
            if (newPlayer.getServer() != null) {
                PlayerRpgData data = RpgStateManager.get(newPlayer.getServer()).getOrCreatePlayer(newPlayer.getUuid());
                applySkillTreeAttributes(newPlayer, data);
                syncPlayer(newPlayer);
            }
        });

        ServerTickEvents.END_SERVER_TICK.register(RpgEvents::onServerTick);

        ServerEntityCombatEvents.AFTER_KILLED_OTHER_ENTITY.register((world, entity, killedEntity) -> {
            if (entity instanceof ServerPlayerEntity player) {
                onPlayerKilledEntity(world, player, killedEntity);
            }
        });

        ArmorSetEffects.registerCombatCallbacks();
    }

    // -------------------------------------------------------------------------
    // Player Join & Starter Kit
    // -------------------------------------------------------------------------
    private static void onPlayerJoin(MinecraftServer server, ServerPlayerEntity player) {
        RpgStateManager state = RpgStateManager.get(server);
        PlayerRpgData data = state.getOrCreatePlayer(player.getUuid());

        if (!data.starterKitGiven) {
            data.starterKitGiven = true;
            data.level = 1;
            data.xp = 0;
            data.recalculateMaxMana();
            data.mana = data.maxMana;
            data.ensureValidSkills();
            state.markDirty();

            for (String relicName : STARTER_RELICS) {
                Item relic = ModItems.get(relicName);
                if (relic != null) {
                    player.getInventory().insertStack(new ItemStack(relic, 1));
                }
            }
            player.getInventory().insertStack(new ItemStack(Items.BREAD, 5));
            giveQuickCastTokens(player, true);

            player.sendMessage(Text.literal("§6§l⚔ BEM-VINDO A AETHERIA RPG v4.3!"), false);
            player.sendMessage(Text.literal("§aUse §e[K]§a (Menu RPG), §e[J]§a (Árvore de Talentos — 24 nós) e §e[R]/[G]/[V]§a para Magias Rápidas e Ultimates!"), false);
        } else {
            data.ensureValidSkills();
            data.recalculateMaxMana();
            giveQuickCastTokens(player, false);
        }

        applySkillTreeAttributes(player, data);
        syncPlayer(player);
    }

    public static void giveQuickCastTokens(ServerPlayerEntity player, boolean force) {
        Item q1 = ModItems.get("quick_cast_1");
        Item q2 = ModItems.get("quick_cast_2");
        if (q1 != null) {
            placeQuickSlot(player, 8, q1, force);
        }
        if (q2 != null) {
            placeQuickSlot(player, 7, q2, force);
        }
    }

    private static void placeQuickSlot(ServerPlayerEntity player, int slot, Item token, boolean force) {
        ItemStack existing = player.getInventory().getStack(slot);
        if (existing.isOf(token)) {
            return;
        }
        if (existing.isEmpty() || force) {
            if (!existing.isEmpty()) {
                ItemStack moved = existing.copy();
                if (!player.getInventory().insertStack(moved)) {
                    player.dropItem(moved, false);
                }
            }
            player.getInventory().setStack(slot, new ItemStack(token, 1));
        }
    }

    // -------------------------------------------------------------------------
    // Skill Tree: Attributes, Invest & Respec
    // -------------------------------------------------------------------------
    public static void applySkillTreeAttributes(ServerPlayerEntity player, PlayerRpgData data) {
        if (player == null || data == null) {
            return;
        }
        Map<String, Integer> ranks = data.treeRankMap();

        int titanRank = SkillTree.getRank(ranks, SkillTree.Node.TITAN_BLOOD);
        int adamantRank = SkillTree.getRank(ranks, SkillTree.Node.ADAMANT_SKIN);
        int devRank = SkillTree.getRank(ranks, SkillTree.Node.DEVASTATING_BLOW);
        int frenzyRank = SkillTree.getRank(ranks, SkillTree.Node.BATTLE_FRENZY);
        int windRank = SkillTree.getRank(ranks, SkillTree.Node.WIND_STEPS);
        int realmRank = SkillTree.getRank(ranks, SkillTree.Node.REALM_SOVEREIGN);

        setTreeModifier(player, EntityAttributes.MAX_HEALTH, MOD_TITAN_BLOOD,
                titanRank * 4.0, EntityAttributeModifier.Operation.ADD_VALUE);
        setTreeModifier(player, EntityAttributes.ARMOR, MOD_ADAMANT_ARMOR,
                adamantRank * 1.5, EntityAttributeModifier.Operation.ADD_VALUE);
        setTreeModifier(player, EntityAttributes.ARMOR_TOUGHNESS, MOD_ADAMANT_TOUGHNESS,
                adamantRank * 0.5, EntityAttributeModifier.Operation.ADD_VALUE);
        setTreeModifier(player, EntityAttributes.KNOCKBACK_RESISTANCE, MOD_DEVASTATING_KB,
                devRank * 0.10, EntityAttributeModifier.Operation.ADD_VALUE);
        setTreeModifier(player, EntityAttributes.ATTACK_SPEED, MOD_BATTLE_FRENZY,
                frenzyRank * 0.06, EntityAttributeModifier.Operation.ADD_MULTIPLIED_BASE);
        setTreeModifier(player, EntityAttributes.MOVEMENT_SPEED, MOD_WIND_STEPS,
                windRank * 0.04, EntityAttributeModifier.Operation.ADD_MULTIPLIED_BASE);
        setTreeModifier(player, EntityAttributes.FALL_DAMAGE_MULTIPLIER, MOD_REALM_FALL,
                realmRank > 0 ? -0.50 : 0.0, EntityAttributeModifier.Operation.ADD_MULTIPLIED_BASE);

        if (player.getHealth() > player.getMaxHealth()) {
            player.setHealth(player.getMaxHealth());
        }
    }

    private static void setTreeModifier(
            ServerPlayerEntity player,
            RegistryEntry<EntityAttribute> attribute,
            Identifier modifierId,
            double value,
            EntityAttributeModifier.Operation operation
    ) {
        EntityAttributeInstance instance = player.getAttributeInstance(attribute);
        if (instance == null) {
            return;
        }
        instance.removeModifier(modifierId);
        if (Math.abs(value) > 1.0e-6) {
            instance.addTemporaryModifier(new EntityAttributeModifier(modifierId, value, operation));
        }
    }

    public static void handleSkillTreeAction(ServerPlayerEntity player, String action, String nodeId) {
        if (player == null || player.getServer() == null) {
            return;
        }
        String normAction = (action == null) ? "" : action.trim().toLowerCase(Locale.ROOT);
        RpgStateManager state = RpgStateManager.get(player.getServer());
        PlayerRpgData data = state.getOrCreatePlayer(player.getUuid());
        ServerWorld sw = player.getServerWorld();

        if ("respec".equals(normAction)) {
            int refunded = data.spentSkillPoints();
            data.encodedTreeRanks = "";
            data.recalculateMaxMana();
            data.maxMana += ArmorSetEffects.getBonusMaxMana(player);
            if (data.mana > data.maxMana) {
                data.mana = data.maxMana;
            }
            state.markDirty();
            applySkillTreeAttributes(player, data);

            sw.playSound(null, player.getBlockPos(), SoundEvents.BLOCK_AMETHYST_BLOCK_CHIME, SoundCategory.PLAYERS, 0.9f, 1.1f);
            sw.spawnParticles(ParticleTypes.ENCHANT, player.getX(), player.getY() + 1.1, player.getZ(), 24, 0.6, 0.7, 0.6, 0.08);
            player.sendMessage(Text.literal("§e↺ Árvore de Talentos redefinida! §a" + refunded + " ponto(s) devolvido(s) §7(Disponíveis: " + data.unspentSkillPoints() + " SP)."), true);
            syncPlayer(player);
            return;
        }

        if ("invest".equals(normAction)) {
            SkillTree.Node node = SkillTree.Node.fromId(nodeId);
            if (node == null) {
                player.sendMessage(Text.literal("§c[Árvore] Talento desconhecido: " + nodeId), true);
                return;
            }
            Map<String, Integer> ranks = data.treeRankMap();
            int unspent = data.unspentSkillPoints();
            if (!SkillTree.canInvest(ranks, unspent, node)) {
                int current = SkillTree.getRank(ranks, node);
                if (unspent <= 0) {
                    player.sendMessage(Text.literal("§c[Árvore] Sem pontos de talento disponíveis (suba de nível!)."), true);
                } else if (current >= node.maxRank) {
                    player.sendMessage(Text.literal("§e[Árvore] " + node.displayName + " já está no rank máximo!"), true);
                } else {
                    int haveBranch = SkillTree.branchPoints(ranks, node.branch);
                    player.sendMessage(Text.literal("§c[Árvore] Requer " + node.reqBranchPoints + " pts em " + node.branch.displayName + " (atual: " + haveBranch + ")."), true);
                }
                sw.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_VILLAGER_NO, SoundCategory.PLAYERS, 0.7f, 1.1f);
                return;
            }

            int nextRank = SkillTree.getRank(ranks, node) + 1;
            ranks.put(node.id, nextRank);
            data.encodedTreeRanks = SkillTree.encodeRanks(ranks);
            data.recalculateMaxMana();
            data.maxMana += ArmorSetEffects.getBonusMaxMana(player);
            if (node == SkillTree.Node.ASTRAL_RESERVOIR) {
                data.mana = Math.min(data.maxMana, data.mana + 20);
            }
            state.markDirty();
            applySkillTreeAttributes(player, data);
            if (node == SkillTree.Node.TITAN_BLOOD) {
                player.heal(4.0f);
            }

            if (node.isKeystone()) {
                sw.playSound(null, player.getBlockPos(), SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundCategory.PLAYERS, 0.9f, 1.15f);
                sw.spawnParticles(ParticleTypes.TOTEM_OF_UNDYING, player.getX(), player.getY() + 1.2, player.getZ(), 32, 0.7, 0.9, 0.7, 0.14);
                player.sendMessage(Text.literal("§6§l★ KEYSTONE DESBLOQUEADA: §e" + node.displayName + " §7— " + node.formatBonus(nextRank)), false);
            } else {
                sw.playSound(null, player.getBlockPos(), SoundEvents.BLOCK_NOTE_BLOCK_CHIME.value(), SoundCategory.PLAYERS, 0.85f, 1.2f + (nextRank * 0.08f));
                sw.spawnParticles(ParticleTypes.ENCHANT, player.getX(), player.getY() + 1.0, player.getZ(), 14, 0.5, 0.6, 0.5, 0.06);
                player.sendMessage(Text.literal("§a✦ " + node.displayName + " §f(" + nextRank + "/" + node.maxRank + ") §7— §e" + node.formatBonus(nextRank)), true);
            }
            syncPlayer(player);
            return;
        }

        player.sendMessage(Text.literal("§c[Árvore] Ação inválida: " + action), true);
    }

    // -------------------------------------------------------------------------
    // Server Tick: Cooldowns, Mana, Armor Sets, Vital Regen, HUD, Rifts
    // -------------------------------------------------------------------------
    private static void onServerTick(MinecraftServer server) {
        tickCounter++;
        RpgStateManager state = RpgStateManager.get(server);
        boolean secondTick = (tickCounter % 20 == 0);
        boolean backpackTick = (tickCounter % 15 == 0);
        boolean vitalTick = (tickCounter % 50 == 0);
        boolean syncTick = (tickCounter % 5 == 0);
        boolean dirty = false;

        for (ServerPlayerEntity player : server.getPlayerManager().getPlayerList()) {
            PlayerRpgData data = state.getOrCreatePlayer(player.getUuid());

            if (data.cd1Ticks > 0) {
                data.cd1Ticks--;
            }
            if (data.cd2Ticks > 0) {
                data.cd2Ticks--;
            }
            if (data.cd3Ticks > 0) {
                data.cd3Ticks--;
            }
            if (data.phoenixCooldownTicks > 0) {
                data.phoenixCooldownTicks--;
            }

            if (secondTick) {
                ArmorSetEffects.applyTickEffects(player, data);

                int baseRegen = 5 + (data.level / 5);
                int totalRegen = baseRegen + ArmorSetEffects.getBonusManaRegen(player, baseRegen);
                int medRank = data.getTreeRank(SkillTree.Node.ETHEREAL_MEDITATION);
                if (medRank > 0) {
                    totalRegen = (int) Math.ceil(totalRegen * (1.0 + 0.15 * medRank));
                }
                if (data.mana < data.maxMana) {
                    data.mana = Math.min(data.maxMana, data.mana + totalRegen);
                    dirty = true;
                }

                applyRealmEnvironment(player);
                applyAnimatorAura(player, data);
            }

            if (backpackTick) {
                BackpackItems.tickPlayerBackpacks(player);
            }

            if (vitalTick && player.isAlive()) {
                int vitalRank = data.getTreeRank(SkillTree.Node.VITAL_REGEN);
                if (vitalRank > 0 && player.getHealth() < player.getMaxHealth()) {
                    player.heal(0.5f * vitalRank);
                }
            }

            if (syncTick) {
                ModNetworking.sendHudSync(player, data, DimensionArchitect.getRealmName(player.getServerWorld()));
            }
        }

        if (dirty) {
            state.markDirty();
        }

        if (tickCounter % 10 == 0 && !ACTIVE_RIFTS.isEmpty()) {
            tickRifts(server);
        }
    }

    private static void applyRealmEnvironment(ServerPlayerEntity player) {
        ServerWorld sw = player.getServerWorld();
        if (sw.getRegistryKey().equals(DimensionArchitect.AETHER)) {
            player.addStatusEffect(new StatusEffectInstance(StatusEffects.JUMP_BOOST, 60, 1, true, false));
            player.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOW_FALLING, 60, 0, true, false));
            if (player.getY() < 12.0) {
                DimensionArchitect.safeTeleport(player, DimensionArchitect.AETHER);
                player.sendMessage(Text.literal("§b☁ Ventos celestes resgataram você para o Santuário!"), true);
            }
        } else if (sw.getRegistryKey().equals(DimensionArchitect.VOID_REALM) && player.getY() < 6.0) {
            DimensionArchitect.safeTeleport(player, DimensionArchitect.VOID_REALM);
            player.sendMessage(Text.literal("§5✦ A Cidadela Estelar puxou você de volta do abismo!"), true);
        }
    }

    private static void applyAnimatorAura(ServerPlayerEntity player, PlayerRpgData data) {
        if (data.auraMode <= 0) {
            return;
        }
        ParticleEffect effect = switch (data.auraMode) {
            case 1 -> ParticleTypes.END_ROD;
            case 2 -> ParticleTypes.SOUL_FIRE_FLAME;
            default -> ParticleTypes.ENCHANT;
        };
        player.getServerWorld().spawnParticles(effect, player.getX(), player.getY() + 1.0, player.getZ(), 4, 0.45, 0.5, 0.45, 0.02);
    }

    // -------------------------------------------------------------------------
    // Class Selection & Skill Binding (Slots 1, 2, 3)
    // -------------------------------------------------------------------------
    public static void handleSelectClass(ServerPlayerEntity player, String classSlug) {
        if (player == null) {
            return;
        }
        RpgClass chosen = RpgClass.fromSlug(classSlug);
        if (chosen == null) {
            player.sendMessage(Text.literal("§c[Aetheria] Classe inválida: " + classSlug), false);
            return;
        }
        RpgStateManager state = RpgStateManager.get(player.getServer());
        PlayerRpgData data = state.getOrCreatePlayer(player.getUuid());
        data.classSlug = chosen.slug;
        data.skill1Id = chosen.defaultSkill1Id();
        data.skill2Id = chosen.defaultSkill2Id();
        data.skill3Id = chosen.defaultSkill3Id();
        data.cd1Ticks = 0;
        data.cd2Ticks = 0;
        data.cd3Ticks = 0;
        state.markDirty();

        Item weapon = ModItems.get(chosen.starterWeaponName);
        if (weapon != null && !playerHasItem(player, weapon)) {
            player.getInventory().insertStack(new ItemStack(weapon, 1));
        }
        giveQuickCastTokens(player, false);

        ServerWorld sw = player.getServerWorld();
        sw.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_PLAYER_LEVELUP, SoundCategory.PLAYERS, 0.9f, 1.15f);
        sw.spawnParticles(ParticleTypes.ENCHANT, player.getX(), player.getY() + 1.1, player.getZ(), 24, 0.7, 0.8, 0.7, 0.08);

        RpgSkill ult = chosen.defaultSkill3();
        player.sendMessage(Text.literal("§a✦ Classe selecionada: §e" + chosen.displayName + "§a!"), true);
        player.sendMessage(Text.literal("§6[Aetheria]§r §e" + chosen.displayName + "§r — §b⚡1 " + chosen.skill1Name + "§r · §d⚡2 " + chosen.skill2Name + "§r · §6★⚡3 " + ult.displayName), false);
        player.sendMessage(Text.literal("§7Personalize ⚡1/⚡2/⚡3 no menu §e[K]§7 e desbloqueie Ultimates na Árvore §e[J]§7!"), false);
        syncPlayer(player);
    }

    public static void handleEquipSkill(ServerPlayerEntity player, int slot, String skillId) {
        if (player == null) {
            return;
        }
        if (slot < 1 || slot > 3) {
            player.sendMessage(Text.literal("§c[Aetheria] Slot inválido: " + slot + " (use 1, 2 ou 3)"), false);
            return;
        }
        RpgSkill skill = RpgSkill.fromId(skillId);
        if (skill == null) {
            player.sendMessage(Text.literal("§c[Aetheria] Magia inválida: " + skillId + " §7(use /aetheria skills para listar as 24 magias)"), false);
            return;
        }

        RpgStateManager state = RpgStateManager.get(player.getServer());
        PlayerRpgData data = state.getOrCreatePlayer(player.getUuid());

        if (skill.isUltimate && !player.isCreative() && data.getTreeRank(SkillTree.Node.CLASS_ULTIMATE) <= 0) {
            player.sendMessage(Text.literal("§c★ Ultimate bloqueada! Desbloqueie a Keystone §6Ascensão Suprema§c na Árvore de Talentos §e[J]§c."), true);
            return;
        }

        switch (slot) {
            case 1 -> {
                data.skill1Id = skill.id;
                data.cd1Ticks = 0;
            }
            case 2 -> {
                data.skill2Id = skill.id;
                data.cd2Ticks = 0;
            }
            default -> {
                data.skill3Id = skill.id;
                data.cd3Ticks = 0;
            }
        }
        state.markDirty();

        ServerWorld sw = player.getServerWorld();
        float pitch = switch (slot) {
            case 1 -> 1.25f;
            case 2 -> 1.45f;
            default -> 1.65f;
        };
        sw.playSound(null, player.getBlockPos(), SoundEvents.BLOCK_NOTE_BLOCK_CHIME.value(), SoundCategory.PLAYERS, 0.85f, pitch);

        String slotBadge = switch (slot) {
            case 1 -> "§6⚡1";
            case 2 -> "§d⚡2";
            default -> "§e★⚡3";
        };
        player.sendMessage(Text.literal(String.format(
                Locale.ROOT,
                "§a✦ Atalho %s §aequipado: %s%s §7(%d MP · %.1fs)",
                slotBadge, skill.colorCode, skill.displayName, skill.cost, skill.cdTicks / 20.0
        )), true);
        ModNetworking.sendHudSync(player, data, DimensionArchitect.getRealmName(sw));
    }

    private static boolean playerHasItem(ServerPlayerEntity player, Item item) {
        for (int i = 0; i < player.getInventory().size(); i++) {
            if (player.getInventory().getStack(i).isOf(item)) {
                return true;
            }
        }
        return false;
    }

    // -------------------------------------------------------------------------
    // Active Class Skills (24 skills: 16 base + 8 Tier-3 Ultimates)
    // -------------------------------------------------------------------------
    public static void handleCastSkill(ServerPlayerEntity player, int slot) {
        castSkillInternal(player, slot, true);
    }

    /** Cast disparado pelo uso do item: silencioso para não duplicar o aviso do payload do cliente. */
    public static void handleCastSkillFromItem(ServerPlayerEntity player, int slot) {
        castSkillInternal(player, slot, false);
    }

    private static void castSkillInternal(ServerPlayerEntity player, int slot, boolean announce) {
        if (player == null) {
            return;
        }
        int normalizedSlot = (slot == 3) ? 3 : ((slot == 2) ? 2 : 1);
        RpgStateManager state = RpgStateManager.get(player.getServer());
        PlayerRpgData data = state.getOrCreatePlayer(player.getUuid());
        data.ensureValidSkills();

        String equippedId = switch (normalizedSlot) {
            case 1 -> data.skill1Id;
            case 2 -> data.skill2Id;
            default -> data.skill3Id;
        };
        RpgSkill skill = RpgSkill.fromId(equippedId);
        if (skill == null) {
            skill = RpgSkill.defaultForClassSlug(data.classSlug, normalizedSlot);
        }

        if (skill.isUltimate && !player.isCreative() && data.getTreeRank(SkillTree.Node.CLASS_ULTIMATE) <= 0) {
            if (announce) {
                player.sendMessage(Text.literal("§c★ Ultimate bloqueada! Invista na Keystone §6Ascensão Suprema§c em §e[J]§c."), true);
            }
            return;
        }

        int currentCd = switch (normalizedSlot) {
            case 1 -> data.cd1Ticks;
            case 2 -> data.cd2Ticks;
            default -> data.cd3Ticks;
        };
        String skillName = skill.displayName;
        int cost = ArmorSetEffects.getEffectiveManaCost(player, skill.cost);

        int hasteRank = data.getTreeRank(SkillTree.Node.RUNIC_HASTE);
        int cdTicks = Math.max(20, (int) Math.round(skill.cdTicks * Math.max(0.35, 1.0 - (0.07 * hasteRank))));

        if (currentCd > 0) {
            double sec = currentCd / 20.0;
            if (announce) {
                player.sendMessage(Text.literal(String.format(Locale.ROOT, "§c⏳ %s em recarga: %.1fs", skillName, sec)), true);
            }
            return;
        }
        if (data.mana < cost && !player.isCreative()) {
            if (announce) {
                player.sendMessage(Text.literal("§9💧 Mana insuficiente para " + skillName + " (" + data.mana + "/" + cost + ")"), true);
            }
            return;
        }

        if (!player.isCreative()) {
            data.mana = Math.max(0, data.mana - cost);
        }
        switch (normalizedSlot) {
            case 1 -> data.cd1Ticks = cdTicks;
            case 2 -> data.cd2Ticks = cdTicks;
            default -> data.cd3Ticks = cdTicks;
        }

        float powerScale = 1.0f + Math.min(1.5f, (data.level - 1) * 0.06f);
        ModNetworking.broadcastPlayerAnim(player, skill.animId);
        executeSkill(player, skill, powerScale);

        // Ressonância Cósmica (COSMIC_RESONANCE): 30% chance reembolsa 50% MP + Nova Arcana AoE
        if (data.getTreeRank(SkillTree.Node.COSMIC_RESONANCE) > 0 && player.getRandom().nextDouble() < 0.30) {
            int refund = Math.max(1, cost / 2);
            data.mana = Math.min(data.maxMana, data.mana + refund);
            ServerWorld sw = player.getServerWorld();
            Vec3d pos = player.getPos();
            damageArea(sw, player, pos, 5.5, 8.5f * powerScale, 0.7, ParticleTypes.END_ROD, HitDamagePayload.ELEMENT_ARCANE);
            sw.spawnParticles(ParticleTypes.ENCHANT, pos.x, pos.y + 1.0, pos.z, 26, 2.2, 0.8, 2.2, 0.12);
            sw.playSound(null, player.getBlockPos(), SoundEvents.BLOCK_AMETHYST_BLOCK_CHIME, SoundCategory.PLAYERS, 0.9f, 1.4f);
            player.sendMessage(Text.literal("§b✦ Ressonância Cósmica! §7(+" + refund + " MP & Nova Arcana)"), true);
        } else if (announce) {
            String prefix = skill.isUltimate ? "§6★ " : "§b⚡ ";
            player.sendMessage(Text.literal(prefix + skillName + " §7(-" + cost + " MP)"), true);
        }

        state.markDirty();
        syncPlayer(player);
    }

    private static void executeSkill(ServerPlayerEntity player, RpgSkill skill, float scale) {
        ServerWorld world = player.getServerWorld();
        Vec3d pos = player.getPos();
        Vec3d look = player.getRotationVector().normalize();
        Vec3d targetPos = pos.add(look.multiply(5.5));

        switch (skill) {
            case GUERREIRO_1 -> {
                damageArea(world, player, pos, 4.5, 9.0f * scale, 0.65, ParticleTypes.SWEEP_ATTACK, HitDamagePayload.ELEMENT_PHYSICAL);
                player.addVelocity(look.x * 0.65, 0.22, look.z * 0.65);
                player.velocityModified = true;
                world.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_PLAYER_ATTACK_SWEEP, SoundCategory.PLAYERS, 1.0f, 0.9f);
            }
            case GUERREIRO_2 -> {
                damageArea(world, player, pos, 6.5, 15.0f * scale, 1.15, ParticleTypes.EXPLOSION, HitDamagePayload.ELEMENT_PHYSICAL);
                player.addStatusEffect(activeEffect(StatusEffects.STRENGTH, 160, 1));
                world.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_GENERIC_EXPLODE.value(), SoundCategory.PLAYERS, 0.85f, 0.85f);
            }
            case GUERREIRO_3 -> {
                // Colosso Imortal (Ultimate)
                damageArea(world, player, pos, 8.0, 24.0f * scale, 1.35, ParticleTypes.EXPLOSION_EMITTER, HitDamagePayload.ELEMENT_PHYSICAL);
                world.spawnParticles(ParticleTypes.SWEEP_ATTACK, pos.x, pos.y + 1.0, pos.z, 18, 3.0, 0.5, 3.0, 0.05);
                player.addStatusEffect(activeEffect(StatusEffects.STRENGTH, 240, 2));
                player.addStatusEffect(activeEffect(StatusEffects.RESISTANCE, 240, 1));
                player.addStatusEffect(activeEffect(StatusEffects.ABSORPTION, 240, 2));
                world.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_GENERIC_EXPLODE.value(), SoundCategory.PLAYERS, 1.0f, 0.7f);
                world.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_RAVAGER_ROAR, SoundCategory.PLAYERS, 0.9f, 0.85f);
            }
            case BRUXO_1 -> {
                int hits = damageArea(world, player, targetPos, 4.5, 10.0f * scale, 0.35, ParticleTypes.SOUL_FIRE_FLAME, HitDamagePayload.ELEMENT_SHADOW);
                if (hits > 0) {
                    player.heal(Math.min(10.0f, hits * 2.5f));
                }
                world.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_EVOKER_PREPARE_SUMMON, SoundCategory.PLAYERS, 0.9f, 0.8f);
            }
            case BRUXO_2 -> {
                List<LivingEntity> targets = getHostileTargets(world, player, targetPos, 5.5);
                for (LivingEntity t : targets) {
                    ArmorSetEffects.dealManagedMagicDamage(world, player, t, 11.0f * scale, HitDamagePayload.ELEMENT_SHADOW);
                    t.addStatusEffect(activeEffect(StatusEffects.WEAKNESS, 200, 1));
                    t.addStatusEffect(activeEffect(StatusEffects.WITHER, 120, 0));
                }
                world.spawnParticles(ParticleTypes.WITCH, targetPos.x, targetPos.y + 1.0, targetPos.z, 28, 2.0, 0.9, 2.0, 0.05);
                world.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_WITHER_SHOOT, SoundCategory.PLAYERS, 0.85f, 0.7f);
            }
            case BRUXO_3 -> {
                // Apocalipse Abissal (Ultimate)
                List<LivingEntity> targets = getHostileTargets(world, player, targetPos, 7.5);
                for (LivingEntity t : targets) {
                    ArmorSetEffects.dealManagedMagicDamage(world, player, t, 25.0f * scale, HitDamagePayload.ELEMENT_SHADOW);
                    t.addStatusEffect(activeEffect(StatusEffects.WITHER, 160, 2));
                    t.addStatusEffect(activeEffect(StatusEffects.WEAKNESS, 200, 1));
                    t.addStatusEffect(activeEffect(StatusEffects.DARKNESS, 140, 0));
                }
                if (!targets.isEmpty()) {
                    player.heal(Math.min(16.0f, targets.size() * 3.0f));
                }
                world.spawnParticles(ParticleTypes.SOUL_FIRE_FLAME, targetPos.x, targetPos.y + 1.0, targetPos.z, 44, 3.2, 1.2, 3.2, 0.08);
                world.spawnParticles(ParticleTypes.REVERSE_PORTAL, targetPos.x, targetPos.y + 1.2, targetPos.z, 36, 2.8, 1.0, 2.8, 0.12);
                world.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_WITHER_SPAWN, SoundCategory.PLAYERS, 0.75f, 0.8f);
            }
            case MAGO_1 -> {
                world.createExplosion(player, targetPos.x, targetPos.y + 0.8, targetPos.z, 1.8f, false, World.ExplosionSourceType.NONE);
                int hits = damageArea(world, player, targetPos, 4.8, 12.0f * scale, 0.6, ParticleTypes.FLAME, HitDamagePayload.ELEMENT_FIRE);
                for (LivingEntity t : getHostileTargets(world, player, targetPos, 4.8)) {
                    t.setOnFireFor(4);
                }
                if (hits == 0) {
                    world.spawnParticles(ParticleTypes.FLAME, targetPos.x, targetPos.y + 0.8, targetPos.z, 24, 1.2, 0.8, 1.2, 0.08);
                }
                world.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_BLAZE_SHOOT, SoundCategory.PLAYERS, 1.0f, 1.0f);
            }
            case MAGO_2 -> {
                damageArea(world, player, pos, 7.5, 16.0f * scale, 1.1, ParticleTypes.END_ROD, HitDamagePayload.ELEMENT_ARCANE);
                world.spawnParticles(ParticleTypes.ENCHANT, pos.x, pos.y + 1.0, pos.z, 36, 3.0, 1.0, 3.0, 0.15);
                world.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_LIGHTNING_BOLT_THUNDER, SoundCategory.PLAYERS, 0.75f, 1.25f);
            }
            case MAGO_3 -> {
                // Meteoro Astral (Ultimate)
                Vec3d meteorPos = pos.add(look.multiply(8.0));
                LightningEntity bolt = EntityType.LIGHTNING_BOLT.create(world, SpawnReason.TRIGGERED);
                if (bolt != null) {
                    bolt.setCosmetic(true);
                    bolt.refreshPositionAfterTeleport(meteorPos.x, meteorPos.y, meteorPos.z);
                    world.spawnEntity(bolt);
                }
                world.createExplosion(player, meteorPos.x, meteorPos.y + 0.6, meteorPos.z, 2.5f, false, World.ExplosionSourceType.NONE);
                damageArea(world, player, meteorPos, 8.5, 28.0f * scale, 1.25, ParticleTypes.FLAME, HitDamagePayload.ELEMENT_FIRE);
                for (LivingEntity t : getHostileTargets(world, player, meteorPos, 8.5)) {
                    t.setOnFireFor(6);
                    t.addStatusEffect(activeEffect(StatusEffects.GLOWING, 140, 0));
                }
                world.spawnParticles(ParticleTypes.END_ROD, meteorPos.x, meteorPos.y + 1.5, meteorPos.z, 48, 3.5, 2.0, 3.5, 0.14);
                world.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_LIGHTNING_BOLT_THUNDER, SoundCategory.PLAYERS, 1.0f, 0.9f);
            }
            case PALADINO_1 -> {
                Box box = new Box(pos.x - 8, pos.y - 4, pos.z - 8, pos.x + 8, pos.y + 4, pos.z + 8);
                for (ServerPlayerEntity ally : world.getEntitiesByClass(ServerPlayerEntity.class, box, Entity::isAlive)) {
                    ally.heal(8.0f * scale);
                    ally.addStatusEffect(activeEffect(StatusEffects.REGENERATION, 160, 1));
                    ally.addStatusEffect(activeEffect(StatusEffects.ABSORPTION, 240, 0));
                }
                world.spawnParticles(ParticleTypes.HEART, pos.x, pos.y + 1.3, pos.z, 18, 1.6, 0.8, 1.6, 0.05);
                world.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_PLAYER_LEVELUP, SoundCategory.PLAYERS, 0.85f, 1.35f);
            }
            case PALADINO_2 -> {
                damageArea(world, player, targetPos, 5.5, 14.0f * scale, 0.8, ParticleTypes.END_ROD, HitDamagePayload.ELEMENT_HOLY);
                player.addStatusEffect(activeEffect(StatusEffects.RESISTANCE, 200, 1));
                world.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_LIGHTNING_BOLT_THUNDER, SoundCategory.PLAYERS, 0.8f, 1.1f);
            }
            case PALADINO_3 -> {
                // Santuário Celestial (Ultimate)
                Box allyBox = new Box(pos.x - 12, pos.y - 5, pos.z - 12, pos.x + 12, pos.y + 5, pos.z + 12);
                for (ServerPlayerEntity ally : world.getEntitiesByClass(ServerPlayerEntity.class, allyBox, Entity::isAlive)) {
                    ally.heal(16.0f * scale);
                    ally.addStatusEffect(activeEffect(StatusEffects.REGENERATION, 240, 1));
                    ally.addStatusEffect(activeEffect(StatusEffects.RESISTANCE, 240, 1));
                    ally.addStatusEffect(activeEffect(StatusEffects.ABSORPTION, 300, 2));
                }
                damageArea(world, player, pos, 7.5, 18.0f * scale, 1.0, ParticleTypes.END_ROD, HitDamagePayload.ELEMENT_HOLY);
                world.spawnParticles(ParticleTypes.TOTEM_OF_UNDYING, pos.x, pos.y + 1.2, pos.z, 40, 3.0, 1.2, 3.0, 0.12);
                world.playSound(null, player.getBlockPos(), SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundCategory.PLAYERS, 0.9f, 1.2f);
            }
            case VAMPIRO_1 -> {
                int hits = damageArea(world, player, pos, 4.2, 10.5f * scale, 0.4, ParticleTypes.CRIMSON_SPORE, HitDamagePayload.ELEMENT_SHADOW);
                if (hits > 0) {
                    player.heal(Math.min(12.0f, hits * 3.0f));
                    world.spawnParticles(ParticleTypes.HEART, pos.x, pos.y + 1.3, pos.z, 8, 0.5, 0.5, 0.5, 0.05);
                }
                world.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_PHANTOM_BITE, SoundCategory.PLAYERS, 1.0f, 0.85f);
            }
            case VAMPIRO_2 -> {
                int hits = damageArea(world, player, pos, 6.5, 15.0f * scale, 0.75, ParticleTypes.DAMAGE_INDICATOR, HitDamagePayload.ELEMENT_SHADOW);
                if (hits > 0) {
                    player.heal(Math.min(14.0f, hits * 3.0f));
                }
                player.addStatusEffect(activeEffect(StatusEffects.SPEED, 160, 1));
                player.addStatusEffect(activeEffect(StatusEffects.INVISIBILITY, 80, 0));
                world.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_WITHER_AMBIENT, SoundCategory.PLAYERS, 0.8f, 1.1f);
            }
            case VAMPIRO_3 -> {
                // Senhor do Sangue (Ultimate)
                List<LivingEntity> targets = getHostileTargets(world, player, pos, 7.5);
                for (LivingEntity t : targets) {
                    ArmorSetEffects.dealManagedMagicDamage(world, player, t, 22.0f * scale, HitDamagePayload.ELEMENT_SHADOW);
                    t.addStatusEffect(activeEffect(StatusEffects.WEAKNESS, 180, 1));
                }
                if (!targets.isEmpty()) {
                    player.heal(Math.min(20.0f, targets.size() * 4.0f));
                }
                player.addStatusEffect(activeEffect(StatusEffects.SPEED, 220, 1));
                player.addStatusEffect(activeEffect(StatusEffects.STRENGTH, 220, 1));
                world.spawnParticles(ParticleTypes.CRIMSON_SPORE, pos.x, pos.y + 1.0, pos.z, 48, 3.2, 1.0, 3.2, 0.08);
                world.spawnParticles(ParticleTypes.DAMAGE_INDICATOR, pos.x, pos.y + 1.2, pos.z, 24, 2.5, 0.8, 2.5, 0.06);
                world.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_WITHER_AMBIENT, SoundCategory.PLAYERS, 1.0f, 0.85f);
            }
            case BARDO_1 -> {
                Box box = new Box(pos.x - 10, pos.y - 4, pos.z - 10, pos.x + 10, pos.y + 4, pos.z + 10);
                for (ServerPlayerEntity ally : world.getEntitiesByClass(ServerPlayerEntity.class, box, Entity::isAlive)) {
                    ally.heal(6.0f * scale);
                    ally.addStatusEffect(activeEffect(StatusEffects.REGENERATION, 200, 0));
                    ally.addStatusEffect(activeEffect(StatusEffects.SPEED, 200, 1));
                }
                world.spawnParticles(ParticleTypes.NOTE, pos.x, pos.y + 1.6, pos.z, 22, 2.0, 0.8, 2.0, 0.2);
                world.playSound(null, player.getBlockPos(), SoundEvents.BLOCK_NOTE_BLOCK_HARP.value(), SoundCategory.PLAYERS, 1.0f, 1.3f);
            }
            case BARDO_2 -> {
                damageArea(world, player, pos, 7.5, 12.5f * scale, 0.85, ParticleTypes.NOTE, HitDamagePayload.ELEMENT_HOLY);
                Box box = new Box(pos.x - 10, pos.y - 4, pos.z - 10, pos.x + 10, pos.y + 4, pos.z + 10);
                for (ServerPlayerEntity ally : world.getEntitiesByClass(ServerPlayerEntity.class, box, Entity::isAlive)) {
                    ally.addStatusEffect(activeEffect(StatusEffects.STRENGTH, 240, 1));
                }
                world.playSound(null, player.getBlockPos(), SoundEvents.BLOCK_NOTE_BLOCK_CHIME.value(), SoundCategory.PLAYERS, 1.0f, 1.0f);
            }
            case BARDO_3 -> {
                // Ópera do Destino (Ultimate)
                damageArea(world, player, pos, 11.0, 20.0f * scale, 1.1, ParticleTypes.NOTE, HitDamagePayload.ELEMENT_HOLY);
                Box box = new Box(pos.x - 12, pos.y - 5, pos.z - 12, pos.x + 12, pos.y + 5, pos.z + 12);
                for (ServerPlayerEntity ally : world.getEntitiesByClass(ServerPlayerEntity.class, box, Entity::isAlive)) {
                    ally.heal(10.0f * scale);
                    ally.addStatusEffect(activeEffect(StatusEffects.STRENGTH, 260, 1));
                    ally.addStatusEffect(activeEffect(StatusEffects.SPEED, 260, 1));
                    ally.addStatusEffect(activeEffect(StatusEffects.HASTE, 260, 1));
                    ally.addStatusEffect(activeEffect(StatusEffects.REGENERATION, 240, 1));
                    ally.addStatusEffect(activeEffect(StatusEffects.ABSORPTION, 240, 1));
                }
                world.spawnParticles(ParticleTypes.NOTE, pos.x, pos.y + 1.6, pos.z, 48, 4.0, 1.2, 4.0, 0.25);
                world.playSound(null, player.getBlockPos(), SoundEvents.BLOCK_NOTE_BLOCK_BELL.value(), SoundCategory.PLAYERS, 1.0f, 1.2f);
                world.playSound(null, player.getBlockPos(), SoundEvents.BLOCK_NOTE_BLOCK_CHIME.value(), SoundCategory.PLAYERS, 1.0f, 1.4f);
            }
            case ARQUEIRO_1 -> {
                for (int i = 0; i < 8; i++) {
                    double ox = (world.random.nextDouble() - 0.5) * 5.0;
                    double oz = (world.random.nextDouble() - 0.5) * 5.0;
                    ArrowEntity arrow = new ArrowEntity(world, targetPos.x + ox, targetPos.y + 8.5, targetPos.z + oz, new ItemStack(Items.ARROW), ItemStack.EMPTY);
                    arrow.setOwner(player);
                    arrow.setVelocity(0, -1.6, 0);
                    arrow.setCritical(true);
                    world.spawnEntity(arrow);
                }
                damageArea(world, player, targetPos, 4.5, 9.0f * scale, 0.3, ParticleTypes.CRIT, HitDamagePayload.ELEMENT_NATURE);
                world.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_ARROW_SHOOT, SoundCategory.PLAYERS, 1.0f, 1.15f);
            }
            case ARQUEIRO_2 -> {
                player.addVelocity(look.x * 1.45, 0.38, look.z * 1.45);
                player.velocityModified = true;
                player.addStatusEffect(activeEffect(StatusEffects.SPEED, 180, 1));
                player.addStatusEffect(activeEffect(StatusEffects.STRENGTH, 160, 0));
                world.spawnParticles(ParticleTypes.CLOUD, pos.x, pos.y + 0.5, pos.z, 16, 0.5, 0.4, 0.5, 0.05);
                world.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_ENDERMAN_TELEPORT, SoundCategory.PLAYERS, 0.8f, 1.4f);
            }
            case ARQUEIRO_3 -> {
                // Tempestade Estelar (Ultimate)
                Vec3d rainCenter = pos.add(look.multiply(7.0));
                for (int i = 0; i < 18; i++) {
                    double ox = (world.random.nextDouble() - 0.5) * 7.5;
                    double oz = (world.random.nextDouble() - 0.5) * 7.5;
                    ArrowEntity arrow = new ArrowEntity(world, rainCenter.x + ox, rainCenter.y + 10.0 + (i % 3), rainCenter.z + oz, new ItemStack(Items.ARROW), ItemStack.EMPTY);
                    arrow.setOwner(player);
                    arrow.setVelocity(0, -1.9, 0);
                    arrow.setCritical(true);
                    arrow.addEffect(activeEffect(StatusEffects.GLOWING, 120, 0));
                    arrow.addEffect(activeEffect(StatusEffects.SLOWNESS, 100, 1));
                    world.spawnEntity(arrow);
                }
                damageArea(world, player, rainCenter, 7.0, 22.0f * scale, 0.45, ParticleTypes.END_ROD, HitDamagePayload.ELEMENT_NATURE);
                player.addStatusEffect(activeEffect(StatusEffects.SPEED, 200, 1));
                player.addStatusEffect(activeEffect(StatusEffects.JUMP_BOOST, 200, 1));
                world.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_ARROW_SHOOT, SoundCategory.PLAYERS, 1.0f, 1.35f);
                world.playSound(null, player.getBlockPos(), SoundEvents.BLOCK_AMETHYST_BLOCK_CHIME, SoundCategory.PLAYERS, 0.9f, 1.3f);
            }
            case ASSASSINO_1 -> {
                player.addVelocity(look.x * 1.35, 0.2, look.z * 1.35);
                player.velocityModified = true;
                damageArea(world, player, targetPos, 3.8, 13.5f * scale, 0.35, ParticleTypes.CRIT, HitDamagePayload.ELEMENT_SHADOW);
                world.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_PLAYER_ATTACK_CRIT, SoundCategory.PLAYERS, 1.0f, 1.2f);
            }
            case ASSASSINO_2 -> {
                for (LivingEntity t : getHostileTargets(world, player, pos, 5.5)) {
                    ArmorSetEffects.dealManagedMagicDamage(world, player, t, 12.0f * scale, HitDamagePayload.ELEMENT_NATURE);
                    t.addStatusEffect(activeEffect(StatusEffects.POISON, 160, 1));
                }
                player.addStatusEffect(activeEffect(StatusEffects.INVISIBILITY, 140, 0));
                player.addStatusEffect(activeEffect(StatusEffects.SPEED, 160, 2));
                world.spawnParticles(ParticleTypes.SMOKE, pos.x, pos.y + 1.0, pos.z, 26, 1.6, 0.8, 1.6, 0.06);
                world.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_PLAYER_ATTACK_SWEEP, SoundCategory.PLAYERS, 1.0f, 1.4f);
            }
            case ASSASSINO_3 -> {
                // Dança das Mil Lâminas (Ultimate)
                player.addVelocity(look.x * 1.55, 0.25, look.z * 1.55);
                player.velocityModified = true;
                for (LivingEntity t : getHostileTargets(world, player, targetPos, 6.5)) {
                    ArmorSetEffects.dealManagedMagicDamage(world, player, t, 26.0f * scale, HitDamagePayload.ELEMENT_SHADOW);
                    t.addStatusEffect(activeEffect(StatusEffects.POISON, 180, 1));
                    t.addStatusEffect(activeEffect(StatusEffects.WEAKNESS, 160, 1));
                }
                player.addStatusEffect(activeEffect(StatusEffects.INVISIBILITY, 160, 0));
                player.addStatusEffect(activeEffect(StatusEffects.SPEED, 180, 2));
                world.spawnParticles(ParticleTypes.SWEEP_ATTACK, targetPos.x, targetPos.y + 1.0, targetPos.z, 20, 2.5, 0.7, 2.5, 0.05);
                world.spawnParticles(ParticleTypes.CRIT, targetPos.x, targetPos.y + 1.0, targetPos.z, 36, 2.5, 0.9, 2.5, 0.14);
                world.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_PLAYER_ATTACK_CRIT, SoundCategory.PLAYERS, 1.0f, 1.45f);
            }
        }
    }

    private static StatusEffectInstance activeEffect(
            RegistryEntry<net.minecraft.entity.effect.StatusEffect> effect,
            int duration,
            int amplifier
    ) {
        // showParticles = true para integração com ParticleEffects 1.4.0
        return new StatusEffectInstance(effect, duration, amplifier, false, true, true);
    }

    private static List<LivingEntity> getHostileTargets(ServerWorld world, ServerPlayerEntity caster, Vec3d center, double radius) {
        Box box = new Box(
                center.x - radius, center.y - radius, center.z - radius,
                center.x + radius, center.y + radius, center.z + radius
        );
        return world.getEntitiesByClass(LivingEntity.class, box, target -> {
            if (!target.isAlive() || target == caster || target instanceof ServerPlayerEntity) {
                return false;
            }
            Identifier id = Registries.ENTITY_TYPE.getId(target.getType());
            return !id.getPath().startsWith("npc_");
        });
    }

    private static int damageArea(
            ServerWorld world,
            ServerPlayerEntity caster,
            Vec3d center,
            double radius,
            float damage,
            double knockback,
            ParticleEffect particle,
            byte elementKind
    ) {
        List<LivingEntity> targets = getHostileTargets(world, caster, center, radius);
        for (LivingEntity target : targets) {
            ArmorSetEffects.dealManagedMagicDamage(world, caster, target, damage, elementKind);
            if (knockback > 0.0) {
                Vec3d diff = target.getPos().subtract(center);
                double len = Math.max(0.1, Math.hypot(diff.x, diff.z));
                target.addVelocity((diff.x / len) * knockback, 0.35 * knockback, (diff.z / len) * knockback);
                target.velocityModified = true;
            }
        }
        world.spawnParticles(particle, center.x, center.y + 1.0, center.z, 20, radius * 0.4, 0.6, radius * 0.4, 0.05);
        return targets.size();
    }

    // -------------------------------------------------------------------------
    // Combat Kill XP, Explorer Fortune Bonus Drops & Level-Up Celebration
    // -------------------------------------------------------------------------
    private static void onPlayerKilledEntity(ServerWorld world, ServerPlayerEntity player, LivingEntity killed) {
        int xpReward = getXpForEntity(killed);
        if (xpReward > 0) {
            awardXp(player, xpReward, killed.getName().getString());
        }

        // Fortuna do Explorador (EXPLORER_FORTUNE: +12%/r chance de drop bônus)
        if (player.getServer() != null) {
            PlayerRpgData data = RpgStateManager.get(player.getServer()).getOrCreatePlayer(player.getUuid());
            int fortuneRank = data.getTreeRank(SkillTree.Node.EXPLORER_FORTUNE);
            if (fortuneRank > 0 && world.random.nextDouble() < (fortuneRank * 0.12)) {
                ItemStack bonusDrop = rollExplorerBonusDrop(world, killed);
                if (!bonusDrop.isEmpty()) {
                    ItemEntity dropEntity = new ItemEntity(world, killed.getX(), killed.getY() + 0.5, killed.getZ(), bonusDrop);
                    world.spawnEntity(dropEntity);
                    world.spawnParticles(ParticleTypes.HAPPY_VILLAGER, killed.getX(), killed.getY() + 0.8, killed.getZ(), 10, 0.4, 0.4, 0.4, 0.05);
                    player.sendMessage(Text.literal("§a✦ Fortuna do Explorador: +" + bonusDrop.getCount() + "× " + bonusDrop.getName().getString()), true);
                }
            }
        }
    }

    private static ItemStack rollExplorerBonusDrop(ServerWorld world, LivingEntity killed) {
        Identifier id = Registries.ENTITY_TYPE.getId(killed.getType());
        String path = id.getPath();
        boolean isBoss = "aetheria".equals(id.getNamespace()) && (
                "ancient_golem".equals(path) || "ignis_overlord".equals(path)
                        || "shadow_queen".equals(path) || "eclipse_archon".equals(path)
        );
        if (isBoss) {
            Item rune = ModItems.get("rune_power");
            return new ItemStack(rune != null ? rune : Items.DIAMOND, 1);
        }
        String[] pool = {"ambar", "mithril_nugget", "ignis_shard", "aether_essence"};
        int roll = world.random.nextInt(pool.length + 2);
        if (roll < pool.length) {
            Item modItem = ModItems.get(pool[roll]);
            if (modItem != null) {
                return new ItemStack(modItem, 1);
            }
        }
        return (roll == pool.length) ? new ItemStack(Items.EMERALD, 1) : new ItemStack(Items.GOLD_NUGGET, 3);
    }

    private static int getXpForEntity(LivingEntity killed) {
        Identifier id = Registries.ENTITY_TYPE.getId(killed.getType());
        if ("aetheria".equals(id.getNamespace())) {
            return switch (id.getPath()) {
                case "ancient_golem" -> 350;
                case "ignis_overlord" -> 500;
                case "shadow_queen" -> 450;
                case "eclipse_archon" -> 700;
                case "cinder_demon" -> 65;
                case "magma_crawler" -> 55;
                case "soul_reaper" -> 75;
                case "aether_valkyrie" -> 85;
                case "void_wraith" -> 95;
                case "crystal_golem" -> 70;
                case "goblin_scout" -> 35;
                case "shadow_skeleton" -> 45;
                default -> 30;
            };
        }
        if (killed instanceof HostileEntity) {
            return 20;
        }
        return 0;
    }

    public static void awardXp(ServerPlayerEntity player, int amount, String reason) {
        if (player == null || amount <= 0) {
            return;
        }
        RpgStateManager state = RpgStateManager.get(player.getServer());
        PlayerRpgData data = state.getOrCreatePlayer(player.getUuid());

        // Caçador Mestre (MASTER_HUNTER: +15%/r XP RPG)
        int hunterRank = data.getTreeRank(SkillTree.Node.MASTER_HUNTER);
        int effectiveAmount = (hunterRank > 0)
                ? (int) Math.round(amount * (1.0 + 0.15 * hunterRank))
                : amount;

        data.xp += effectiveAmount;

        boolean leveledUp = false;
        while (data.xp >= data.nextXp()) {
            data.xp -= data.nextXp();
            data.level++;
            data.recalculateMaxMana();
            data.maxMana += ArmorSetEffects.getBonusMaxMana(player);
            data.mana = data.maxMana;
            leveledUp = true;
        }
        state.markDirty();

        if (leveledUp) {
            player.heal(player.getMaxHealth());
            ServerWorld sw = player.getServerWorld();
            sw.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_PLAYER_LEVELUP, SoundCategory.PLAYERS, 1.0f, 1.0f);
            sw.spawnParticles(ParticleTypes.TOTEM_OF_UNDYING, player.getX(), player.getY() + 1.2, player.getZ(), 36, 0.8, 1.0, 0.8, 0.15);
            player.sendMessage(Text.literal("§6§l★ SUBIU PARA O NÍVEL " + data.level + "! §e(Mana Máx: " + data.maxMana + " · Pontos de Talento: " + data.unspentSkillPoints() + " SP · [J])"), false);
        } else {
            player.sendMessage(Text.literal("§a+" + effectiveAmount + " XP §7(" + reason + " · " + data.xp + "/" + data.nextXp() + ")"), true);
        }
        syncPlayer(player);
    }

    public static void syncPlayer(ServerPlayerEntity player) {
        if (player == null || player.getServer() == null) {
            return;
        }
        RpgStateManager state = RpgStateManager.get(player.getServer());
        PlayerRpgData data = state.getOrCreatePlayer(player.getUuid());
        ModNetworking.sendHudSync(player, data, DimensionArchitect.getRealmName(player.getServerWorld()));
    }

    // -------------------------------------------------------------------------
    // 5-Wave Arcane Rift Event
    // -------------------------------------------------------------------------
    public static void toggleRift(ServerPlayerEntity player) {
        UUID id = player.getUuid();
        ActiveRift existing = ACTIVE_RIFTS.remove(id);
        if (existing != null) {
            existing.discardEntities(player.getServerWorld());
            player.sendMessage(Text.literal("§e🌀 Fenda Arcana cancelada."), false);
            return;
        }
        ActiveRift rift = new ActiveRift(player.getServerWorld().getRegistryKey(), player.getBlockPos());
        ACTIVE_RIFTS.put(id, rift);
        spawnRiftWave(player, rift);
    }

    private static void spawnRiftWave(ServerPlayerEntity player, ActiveRift rift) {
        ServerWorld sw = player.getServerWorld();
        rift.entityIds.clear();
        sw.playSound(null, rift.center, SoundEvents.ENTITY_EVOKER_PREPARE_SUMMON, SoundCategory.HOSTILE, 1.0f, 0.9f);
        sw.spawnParticles(ParticleTypes.PORTAL, rift.center.getX() + 0.5, rift.center.getY() + 1.2, rift.center.getZ() + 0.5, 40, 2.5, 1.0, 2.5, 0.1);

        player.sendMessage(Text.literal("§d§l🌀 FENDA ARCANA — ONDA " + rift.wave + "/5!"), false);

        switch (rift.wave) {
            case 1 -> spawnWaveMobs(sw, rift, ModEntities.GOBLIN_SCOUT, 4);
            case 2 -> {
                spawnWaveMobs(sw, rift, ModEntities.GOBLIN_SCOUT, 3);
                spawnWaveMobs(sw, rift, ModEntities.SHADOW_SKELETON, 2);
            }
            case 3 -> {
                spawnWaveMobs(sw, rift, ModEntities.SHADOW_SKELETON, 3);
                spawnWaveMobs(sw, rift, ModEntities.CRYSTAL_GOLEM, 2);
            }
            case 4 -> {
                spawnWaveMobs(sw, rift, ModEntities.CRYSTAL_GOLEM, 3);
                spawnWaveMobs(sw, rift, ModEntities.SHADOW_SKELETON, 3);
            }
            default -> {
                spawnWaveMobs(sw, rift, ModEntities.CRYSTAL_GOLEM, 2);
                spawnWaveMobs(sw, rift, ModEntities.ANCIENT_GOLEM, 1);
            }
        }
    }

    private static void spawnWaveMobs(ServerWorld sw, ActiveRift rift, EntityType<? extends MobEntity> type, int count) {
        for (int i = 0; i < count; i++) {
            double angle = sw.random.nextDouble() * Math.PI * 2.0;
            double dist = 5.0 + sw.random.nextDouble() * 3.5;
            BlockPos pos = rift.center.add((int) Math.round(Math.cos(angle) * dist), 1, (int) Math.round(Math.sin(angle) * dist));
            MobEntity mob = type.spawn(sw, pos, SpawnReason.EVENT);
            if (mob != null) {
                mob.setCustomName(Text.literal("§d[Fenda " + rift.wave + "/5] §f" + mob.getType().getName().getString()));
                rift.entityIds.add(mob.getUuid());
            }
        }
    }

    private static void tickRifts(MinecraftServer server) {
        Iterator<Map.Entry<UUID, ActiveRift>> it = ACTIVE_RIFTS.entrySet().iterator();
        while (it.hasNext()) {
            Map.Entry<UUID, ActiveRift> entry = it.next();
            ServerPlayerEntity player = server.getPlayerManager().getPlayer(entry.getKey());
            ActiveRift rift = entry.getValue();
            ServerWorld sw = server.getWorld(rift.worldKey);

            if (player == null || sw == null || !player.isAlive()
                    || !player.getServerWorld().getRegistryKey().equals(rift.worldKey)
                    || player.getBlockPos().getSquaredDistance(rift.center) > 48.0 * 48.0) {
                if (sw != null) {
                    rift.discardEntities(sw);
                }
                if (player != null) {
                    player.sendMessage(Text.literal("§c🌀 Fenda Arcana encerrada (você saiu da arena)."), false);
                }
                it.remove();
                continue;
            }

            rift.entityIds.removeIf(uuid -> {
                Entity e = sw.getEntity(uuid);
                return e == null || !e.isAlive();
            });

            if (rift.entityIds.isEmpty()) {
                if (rift.wave < 5) {
                    awardXp(player, 45 * rift.wave, "Onda " + rift.wave + " da Fenda");
                    rift.wave++;
                    spawnRiftWave(player, rift);
                } else {
                    RpgStateManager state = RpgStateManager.get(server);
                    PlayerRpgData data = state.getOrCreatePlayer(player.getUuid());
                    data.riftClears++;
                    state.markDirty();

                    awardXp(player, 300, "Fenda Arcana Concluída");
                    Item mithril = ModItems.get("mithril_ingot");
                    Item rune = ModItems.get("rune_power");
                    if (mithril != null) {
                        player.getInventory().insertStack(new ItemStack(mithril, 3));
                    }
                    if (rune != null) {
                        player.getInventory().insertStack(new ItemStack(rune, 1));
                    }
                    sw.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_PLAYER_LEVELUP, SoundCategory.PLAYERS, 1.0f, 1.0f);
                    player.sendMessage(Text.literal("§d§l🏆 FENDA ARCANA VENCIDA! §e(+300 XP, 3x Barra de Mithril, 1x Runa de Poder)"), false);
                    it.remove();
                }
            }
        }
    }

    private static final class ActiveRift {
        final net.minecraft.registry.RegistryKey<World> worldKey;
        final BlockPos center;
        final List<UUID> entityIds = new ArrayList<>();
        int wave = 1;

        ActiveRift(net.minecraft.registry.RegistryKey<World> worldKey, BlockPos center) {
            this.worldKey = worldKey;
            this.center = center;
        }

        void discardEntities(ServerWorld world) {
            for (UUID uuid : entityIds) {
                Entity e = world.getEntity(uuid);
                if (e != null && e.isAlive()) {
                    e.discard();
                }
            }
            entityIds.clear();
        }
    }
}
