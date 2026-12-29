package com.aetheria.command;

import com.aetheria.entity.ModEntities;
import com.aetheria.rpg.PlayerRpgData;
import com.aetheria.rpg.RpgClass;
import com.aetheria.rpg.RpgEvents;
import com.aetheria.rpg.RpgSkill;
import com.aetheria.rpg.RpgStateManager;
import com.aetheria.rpg.SkillTree;
import com.aetheria.world.DimensionArchitect;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.suggestion.SuggestionProvider;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.minecraft.command.CommandSource;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.SpawnReason;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.command.CommandManager;
import net.minecraft.server.command.ServerCommandSource;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.math.BlockPos;

import java.util.Arrays;
import java.util.List;
import java.util.Locale;
import java.util.Map;

public final class ModCommands {

    private static final SuggestionProvider<ServerCommandSource> CLASS_SUGGESTIONS = (ctx, builder) ->
            CommandSource.suggestMatching(
                    List.of("guerreiro", "bruxo", "mago", "paladino", "vampiro", "bardo", "arqueiro", "assassino"),
                    builder
            );

    private static final SuggestionProvider<ServerCommandSource> SKILL_SUGGESTIONS = (ctx, builder) ->
            CommandSource.suggestMatching(
                    Arrays.stream(RpgSkill.values()).map(s -> s.id).toList(),
                    builder
            );

    private static final SuggestionProvider<ServerCommandSource> NODE_SUGGESTIONS = (ctx, builder) ->
            CommandSource.suggestMatching(
                    Arrays.stream(SkillTree.Node.values()).map(n -> n.id).toList(),
                    builder
            );

    private static final SuggestionProvider<ServerCommandSource> REALM_SUGGESTIONS = (ctx, builder) ->
            CommandSource.suggestMatching(
                    List.of("overworld", "nether", "aether", "void"),
                    builder
            );

    private static final SuggestionProvider<ServerCommandSource> BOSS_SUGGESTIONS = (ctx, builder) ->
            CommandSource.suggestMatching(
                    List.of("ancient_golem", "ignis_overlord", "shadow_queen", "eclipse_archon"),
                    builder
            );

    private ModCommands() {
    }

    public static void register() {
        CommandRegistrationCallback.EVENT.register((dispatcher, registryAccess, environment) -> {
            dispatcher.register(CommandManager.literal("aetheria")
                    .executes(ctx -> sendHelp(ctx.getSource()))
                    .then(CommandManager.literal("help")
                            .executes(ctx -> sendHelp(ctx.getSource())))
                    .then(CommandManager.literal("class")
                            .then(CommandManager.argument("slug", StringArgumentType.word())
                                    .suggests(CLASS_SUGGESTIONS)
                                    .executes(ctx -> {
                                        ServerPlayerEntity player = ctx.getSource().getPlayerOrThrow();
                                        String slug = StringArgumentType.getString(ctx, "slug");
                                        RpgEvents.handleSelectClass(player, slug);
                                        return 1;
                                    })))
                    .then(CommandManager.literal("skill")
                            .then(CommandManager.argument("slot", IntegerArgumentType.integer(1, 3))
                                    .executes(ctx -> {
                                        ServerPlayerEntity player = ctx.getSource().getPlayerOrThrow();
                                        int slot = IntegerArgumentType.getInteger(ctx, "slot");
                                        RpgEvents.handleCastSkill(player, slot);
                                        return 1;
                                    })))
                    .then(CommandManager.literal("bind")
                            .then(CommandManager.argument("slot", IntegerArgumentType.integer(1, 3))
                                    .then(CommandManager.argument("skill_id", StringArgumentType.word())
                                            .suggests(SKILL_SUGGESTIONS)
                                            .executes(ctx -> {
                                                ServerPlayerEntity player = ctx.getSource().getPlayerOrThrow();
                                                int slot = IntegerArgumentType.getInteger(ctx, "slot");
                                                String skillId = StringArgumentType.getString(ctx, "skill_id");
                                                RpgEvents.handleEquipSkill(player, slot, skillId);
                                                return 1;
                                            }))))
                    .then(CommandManager.literal("skills")
                            .executes(ctx -> sendSkillsList(ctx.getSource())))
                    .then(CommandManager.literal("tree")
                            .executes(ctx -> sendTreeSummary(ctx.getSource().getPlayerOrThrow()))
                            .then(CommandManager.literal("invest")
                                    .then(CommandManager.argument("node_id", StringArgumentType.word())
                                            .suggests(NODE_SUGGESTIONS)
                                            .executes(ctx -> {
                                                ServerPlayerEntity player = ctx.getSource().getPlayerOrThrow();
                                                String nodeId = StringArgumentType.getString(ctx, "node_id");
                                                RpgEvents.handleSkillTreeAction(player, "invest", nodeId);
                                                return 1;
                                            }))))
                    .then(CommandManager.literal("respec")
                            .executes(ctx -> {
                                ServerPlayerEntity player = ctx.getSource().getPlayerOrThrow();
                                RpgEvents.handleSkillTreeAction(player, "respec", "");
                                return 1;
                            }))
                    .then(CommandManager.literal("realm")
                            .then(CommandManager.argument("target", StringArgumentType.word())
                                    .suggests(REALM_SUGGESTIONS)
                                    .executes(ctx -> {
                                        ServerPlayerEntity player = ctx.getSource().getPlayerOrThrow();
                                        String realm = StringArgumentType.getString(ctx, "target");
                                        DimensionArchitect.safeTeleportByName(player, realm);
                                        return 1;
                                    })))
                    .then(CommandManager.literal("stats")
                            .executes(ctx -> {
                                ServerPlayerEntity player = ctx.getSource().getPlayerOrThrow();
                                RpgStateManager state = RpgStateManager.get(player.getServer());
                                PlayerRpgData data = state.getOrCreatePlayer(player.getUuid());
                                RpgClass cls = RpgClass.fromSlug(data.classSlug);
                                String clsName = cls != null ? cls.displayName : "Nenhuma";
                                String realm = DimensionArchitect.getRealmName(player.getServerWorld());
                                RpgSkill sk1 = RpgSkill.resolveOrDefault(data.skill1Id, data.classSlug, 1);
                                RpgSkill sk2 = RpgSkill.resolveOrDefault(data.skill2Id, data.classSlug, 2);
                                RpgSkill sk3 = RpgSkill.resolveOrDefault(data.skill3Id, data.classSlug, 3);
                                player.sendMessage(Text.literal("§6§l=== ✦ STATUS AETHERIA RPG v4.3 ==="), false);
                                player.sendMessage(Text.literal("§e• Classe: §f" + clsName + " §7(Estágio E" + data.classStage() + ")"), false);
                                player.sendMessage(Text.literal("§e• Nível: §f" + data.level + " §7(" + data.xp + "/" + data.nextXp() + " XP)"), false);
                                player.sendMessage(Text.literal("§b• Mana: §f" + data.mana + "/" + data.maxMana), false);
                                player.sendMessage(Text.literal("§a• Talentos: §f" + data.spentSkillPoints() + "/" + data.totalSkillPoints() + " SP §7(Livres: §e" + data.unspentSkillPoints() + "§7 · [J])"), false);
                                player.sendMessage(Text.literal("§6• Atalhos: §6⚡1 §f" + sk1.displayName + " §r· §d⚡2 §f" + sk2.displayName + " §r· §e★⚡3 §f" + sk3.displayName), false);
                                player.sendMessage(Text.literal("§d• Reino Atual: §f" + realm + " §7· Fendas vencidas: §d" + data.riftClears), false);
                                return 1;
                            }))
                    .then(CommandManager.literal("qtokens")
                            .executes(ctx -> {
                                ServerPlayerEntity player = ctx.getSource().getPlayerOrThrow();
                                RpgEvents.giveQuickCastTokens(player, true);
                                player.sendMessage(Text.literal("§a⚡ Emblemas Quick-Cast (⚡1 e ⚡2) restaurados nos slots 8 e 9 da hotbar!"), false);
                                return 1;
                            }))
                    .then(CommandManager.literal("boss")
                            .requires(source -> source.hasPermissionLevel(2))
                            .then(CommandManager.argument("boss_id", StringArgumentType.word())
                                    .suggests(BOSS_SUGGESTIONS)
                                    .executes(ctx -> {
                                        ServerPlayerEntity player = ctx.getSource().getPlayerOrThrow();
                                        String bossId = StringArgumentType.getString(ctx, "boss_id");
                                        return spawnBoss(player, bossId);
                                    })))
            );
        });
    }

    private static int sendHelp(ServerCommandSource source) {
        source.sendFeedback(() -> Text.literal(
                "§6§l[Aetheria RPG v4.3]§r Comandos:\n"
                        + "§e/aetheria help§7 — Exibe esta ajuda\n"
                        + "§e/aetheria class <slug>§7 — Escolhe uma das 8 classes\n"
                        + "§e/aetheria skill <1|2|3>§7 — Dispara Magia Rápida 1, 2 ou Ultimate 3\n"
                        + "§e/aetheria bind <1|2|3> <skill_id>§7 — Equipa qualquer uma das 24 magias em ⚡1, ⚡2 ou ⚡3\n"
                        + "§e/aetheria skills§7 — Lista todos os 24 IDs de magias (16 base + 8 Ultimates)\n"
                        + "§e/aetheria tree [invest <node_id>]§7 — Exibe sua Árvore de Talentos (24 nós) ou investe pontos\n"
                        + "§e/aetheria respec§7 — Redefine todos os pontos da Árvore de Talentos\n"
                        + "§e/aetheria realm <overworld|nether|aether|void>§7 — Viaja entre os 4 reinos\n"
                        + "§e/aetheria stats§7 — Exibe nível, XP, mana, talentos, atalhos e classe\n"
                        + "§e/aetheria qtokens§7 — Restaura emblemas ⚡1/⚡2 na hotbar\n"
                        + "§e/aetheria boss <ancient_golem|ignis_overlord|shadow_queen|eclipse_archon>§7 — Invoca um boss"
        ), false);
        return 1;
    }

    private static int sendTreeSummary(ServerPlayerEntity player) {
        RpgStateManager state = RpgStateManager.get(player.getServer());
        PlayerRpgData data = state.getOrCreatePlayer(player.getUuid());
        Map<String, Integer> ranks = data.treeRankMap();

        player.sendMessage(Text.literal("§6§l=== 🌳 ÁRVORE DE TALENTOS AETHERIA (24 NÓS) ==="), false);
        player.sendMessage(Text.literal(
                "§e• Pontos: §a" + data.unspentSkillPoints() + " disponíveis §7(" + data.spentSkillPoints() + "/" + data.totalSkillPoints() + " gastos)"
        ), false);

        for (SkillTree.Branch branch : SkillTree.Branch.values()) {
            int pts = SkillTree.branchPoints(ranks, branch);
            String color = switch (branch) {
                case COMBAT -> "§c";
                case ARCANE -> "§b";
                case GUARDIAN -> "§6";
                case HUNTER -> "§a";
            };
            StringBuilder line = new StringBuilder();
            line.append(color).append("■ ").append(branch.displayName).append(" §7(").append(pts).append(" pts): ");
            boolean any = false;
            for (SkillTree.Node node : SkillTree.nodesForBranch(branch)) {
                int r = SkillTree.getRank(ranks, node);
                if (r > 0) {
                    if (any) {
                        line.append("§8, ");
                    }
                    line.append("§f").append(node.displayName).append(" §e").append(r).append("/").append(node.maxRank);
                    any = true;
                }
            }
            if (!any) {
                line.append("§8Nenhum talento investido");
            }
            player.sendMessage(Text.literal(line.toString()), false);
        }

        player.sendMessage(Text.literal("§7Pressione §e[J]§7 para abrir a tela visual, §e/aetheria tree invest <node_id>§7 ou §e/aetheria respec§7."), false);
        return 1;
    }

    private static int sendSkillsList(ServerCommandSource source) {
        StringBuilder sb = new StringBuilder();
        sb.append("§6§l=== ✦ BIBLIOTECA DE MAGIAS AETHERIA (24) ===§r\n");
        for (RpgClass cls : RpgClass.values()) {
            RpgSkill s1 = cls.defaultSkill1();
            RpgSkill s2 = cls.defaultSkill2();
            RpgSkill s3 = cls.defaultSkill3();
            sb.append(String.format(
                    Locale.ROOT,
                    "%s%s: §f%s §7(%s, %dMP) §8| §f%s §7(%s, %dMP) §8| §6★%s §7(%s, %dMP)\n",
                    s1.colorCode, cls.displayName,
                    s1.id, s1.displayName, s1.cost,
                    s2.id, s2.displayName, s2.cost,
                    s3.id, s3.displayName, s3.cost
            ));
        }
        sb.append("§7Use §e/aetheria bind <1|2|3> <skill_id>§7 ou o menu §e[K]§7 para equipar!");
        source.sendFeedback(() -> Text.literal(sb.toString()), false);
        return 1;
    }

    private static int spawnBoss(ServerPlayerEntity player, String bossId) {
        String key = bossId.trim().toLowerCase(Locale.ROOT);
        EntityType<? extends MobEntity> type;
        String displayName;
        switch (key) {
            case "ancient_golem" -> {
                type = ModEntities.ANCIENT_GOLEM;
                displayName = "§e🗿 Golem Ancestral";
            }
            case "ignis_overlord" -> {
                type = ModEntities.IGNIS_OVERLORD;
                displayName = "§c🔥 Ignaroth — Senhor das Cinzas";
            }
            case "shadow_queen" -> {
                type = ModEntities.SHADOW_QUEEN;
                displayName = "§5♛ Rainha Sombria";
            }
            case "eclipse_archon" -> {
                type = ModEntities.ECLIPSE_ARCHON;
                displayName = "§5☄ Arconte do Eclipse";
            }
            default -> {
                player.sendMessage(Text.literal("§cBoss desconhecido: " + bossId + " (use ancient_golem, ignis_overlord, shadow_queen ou eclipse_archon)"), false);
                return 0;
            }
        }

        ServerWorld sw = player.getServerWorld();
        BlockPos pos = player.getBlockPos().add(
                (int) Math.round(player.getRotationVector().x * 6.0),
                1,
                (int) Math.round(player.getRotationVector().z * 6.0)
        );
        MobEntity boss = type.spawn(sw, pos, SpawnReason.COMMAND);
        if (boss == null) {
            player.sendMessage(Text.literal("§cNão foi possível invocar o boss nesta posição."), false);
            return 0;
        }
        sw.playSound(null, pos, SoundEvents.ENTITY_WITHER_SPAWN, SoundCategory.HOSTILE, 1.0f, 0.9f);
        sw.spawnParticles(ParticleTypes.SOUL_FIRE_FLAME, pos.getX() + 0.5, pos.getY() + 1.5, pos.getZ() + 0.5, 36, 1.2, 1.2, 1.2, 0.08);
        player.sendMessage(Text.literal("§c⚠ " + displayName + " §cfoi invocado!"), false);
        return 1;
    }
}
