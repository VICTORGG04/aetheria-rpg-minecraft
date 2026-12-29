package com.aetheria.rpg;

import com.aetheria.AetheriaMod;
import com.aetheria.network.ModNetworking;
import com.aetheria.registry.CustomArmorItem;
import com.aetheria.registry.RangedWeapons;
import net.minecraft.component.DataComponentTypes;
import net.minecraft.component.type.AttributeModifierSlot;
import net.minecraft.component.type.AttributeModifiersComponent;
import net.minecraft.component.type.EquippableComponent;
import net.minecraft.component.type.LoreComponent;
import net.minecraft.component.type.NbtComponent;
import net.minecraft.entity.attribute.EntityAttributeModifier;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.item.ArmorItem;
import net.minecraft.item.AxeItem;
import net.minecraft.item.BowItem;
import net.minecraft.item.CrossbowItem;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.MaceItem;
import net.minecraft.item.SwordItem;
import net.minecraft.item.TridentItem;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.registry.Registries;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.MutableText;
import net.minecraft.text.Text;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.util.Identifier;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * Sistema progressivo de Reforja do Martelo Rúnico (+0 -> +5) — fonte única de verdade.
 *
 * Suporta todas as armas (corpo-a-corpo e à distância) e todas as peças de armadura
 * (de classe e avulsas), exigindo XP progressivo + 1 minério/barra + 1 drop de monstro,
 * com taxa de acerto por nível e proteção total do item em caso de falha.
 */
public final class ReforgeSystem {

    public static final int MAX_LEVEL = 5;
    public static final String NBT_KEY = "aetheria_reforge";
    private static final String LEGACY_NBT_KEY = "aetheria_reforge_level";

    public static final double WEAPON_DAMAGE_PER_LEVEL = 2.0;
    public static final double ARMOR_DEFENSE_PER_LEVEL = 1.0;
    public static final double ARMOR_TOUGHNESS_PER_HIGH_LEVEL = 0.5;

    private static final Identifier WEAPON_DAMAGE_MODIFIER_ID = AetheriaMod.id("runic_reforge_bonus");
    private static final String ARMOR_DEFENSE_PREFIX = "reforge_armor_defense_";
    private static final String ARMOR_TOUGHNESS_PREFIX = "reforge_armor_toughness_";

    public static final String[] TIER_NAMES = {
            "Comum", "Incomum", "Raro", "Épico", "Lendário", "MÍTICO"
    };

    public static final String[] TIER_COLORS = {
            "§f", "§a", "§9", "§5", "§6", "§d§l"
    };

    public static final List<ReforgeStep> STEPS = List.of(
            new ReforgeStep(
                    0, 1, "Incomum", "§a", 95.0, 100,
                    AetheriaMod.id("ambar"), 2, "Âmbar",
                    Identifier.ofVanilla("rotten_flesh"), 2, "Carne Podre", "Drop do Overworld"
            ),
            new ReforgeStep(
                    1, 2, "Raro", "§9", 80.0, 200,
                    AetheriaMod.id("aco_ingot"), 2, "Barra de Aço Rochoso",
                    Identifier.ofVanilla("bone"), 2, "Osso", "Drop do Overworld"
            ),
            new ReforgeStep(
                    2, 3, "Épico", "§5", 65.0, 350,
                    AetheriaMod.id("mithril_ingot"), 2, "Barra de Mithril",
                    AetheriaMod.id("ignis_shard"), 2, "Fragmento de Ignis", "Drop de Umbra Pyra"
            ),
            new ReforgeStep(
                    3, 4, "Lendário", "§6", 45.0, 550,
                    AetheriaMod.id("adamantita_ingot"), 2, "Barra de Adamantita",
                    AetheriaMod.id("aether_essence"), 2, "Essência de Éter", "Essência do Éter Celeste"
            ),
            new ReforgeStep(
                    4, 5, "MÍTICO", "§d§l", 28.0, 850,
                    AetheriaMod.id("ignis_ingot"), 2, "Barra de Ignis",
                    AetheriaMod.id("eclipse_sigil"), 1, "Selo do Eclipse", "Drop de Chefe"
            )
    );

    private ReforgeSystem() {
    }

    public enum TargetKind {
        NONE,
        MELEE_WEAPON,
        RANGED_WEAPON,
        ARMOR
    }

    public record ReforgeStep(
            int fromLevel,
            int toLevel,
            String tierName,
            String tierColor,
            double successRate,
            int xpCost,
            Identifier oreMaterialId,
            int oreCount,
            String oreLabel,
            Identifier dropMaterialId,
            int dropCount,
            String dropLabel,
            String dropSource
    ) {
        public Item oreItem() {
            return Registries.ITEM.get(this.oreMaterialId);
        }

        public Item dropItem() {
            return Registries.ITEM.get(this.dropMaterialId);
        }
    }

    // =========================================================================
    // Consultas de nível, tabela e bônus
    // =========================================================================

    public static int getLevel(ItemStack stack) {
        return getReforgeLevel(stack);
    }

    public static int getReforgeLevel(ItemStack stack) {
        if (stack == null || stack.isEmpty()) {
            return 0;
        }
        NbtComponent customData = stack.get(DataComponentTypes.CUSTOM_DATA);
        if (customData == null) {
            return 0;
        }
        NbtCompound tag = customData.copyNbt();
        int level = Math.max(tag.getInt(NBT_KEY), tag.getInt(LEGACY_NBT_KEY));
        return Math.max(0, Math.min(MAX_LEVEL, level));
    }

    public static ReforgeStep getNextStep(int currentLevel) {
        if (currentLevel < 0 || currentLevel >= STEPS.size()) {
            return null;
        }
        return STEPS.get(currentLevel);
    }

    public static double getWeaponDamageBonus(int level) {
        return Math.max(0, Math.min(MAX_LEVEL, level)) * WEAPON_DAMAGE_PER_LEVEL;
    }

    public static double getWeaponDamageBonus(ItemStack stack) {
        return getWeaponDamageBonus(getReforgeLevel(stack));
    }

    public static double getArmorDefenseBonus(int level) {
        return Math.max(0, Math.min(MAX_LEVEL, level)) * ARMOR_DEFENSE_PER_LEVEL;
    }

    public static double getArmorToughnessBonus(int level) {
        int clamped = Math.max(0, Math.min(MAX_LEVEL, level));
        return clamped >= 3 ? (clamped - 2) * ARMOR_TOUGHNESS_PER_HIGH_LEVEL : 0.0;
    }

    public static TargetKind classify(ItemStack stack) {
        if (stack == null || stack.isEmpty()) {
            return TargetKind.NONE;
        }
        Item item = stack.getItem();
        Identifier id = Registries.ITEM.getId(item);
        String path = id.getPath();

        // O próprio Martelo Rúnico nunca é alvo de reforja
        if (AetheriaMod.MOD_ID.equals(id.getNamespace()) && "runic_hammer".equals(path)) {
            return TargetKind.NONE;
        }

        if (item instanceof CustomArmorItem || item instanceof ArmorItem) {
            return TargetKind.ARMOR;
        }

        if (item instanceof RangedWeapons.RangedStaffItem
                || item instanceof RangedWeapons.BardInstrumentItem
                || item instanceof RangedWeapons.AetheriaBowItem
                || item instanceof BowItem
                || item instanceof CrossbowItem) {
            return TargetKind.RANGED_WEAPON;
        }

        if (item instanceof SwordItem
                || item instanceof AxeItem
                || item instanceof TridentItem
                || item instanceof MaceItem) {
            return TargetKind.MELEE_WEAPON;
        }

        if (AetheriaMod.MOD_ID.equals(id.getNamespace()) && (
                path.endsWith("_arma")
                        || path.contains("sword")
                        || path.contains("axe")
                        || path.contains("blade")
                        || path.contains("lance")
                        || path.contains("machado")
                        || path.contains("martelo")
                        || path.contains("adaga")
                        || path.contains("punhal")
                        || path.contains("lamina")
        )) {
            return TargetKind.MELEE_WEAPON;
        }

        return TargetKind.NONE;
    }

    public static boolean isUpgradeable(ItemStack stack) {
        return classify(stack) != TargetKind.NONE;
    }

    public static ItemStack findTarget(ServerPlayerEntity player, Hand hammerHand) {
        // 1) Inspeciona offhand primeiro (ou mão principal se o martelo estiver na offhand)
        ItemStack hammerStack = player.getStackInHand(hammerHand);
        ItemStack offhand = player.getOffHandStack();
        if (offhand != hammerStack && isUpgradeable(offhand)) {
            return offhand;
        }
        if (hammerHand == Hand.OFF_HAND) {
            ItemStack mainhand = player.getMainHandStack();
            if (mainhand != hammerStack && isUpgradeable(mainhand)) {
                return mainhand;
            }
        }

        // 2) Fallback: primeira arma ou armadura elegível na hotbar (slots 0..8)
        for (int slot = 0; slot < 9; slot++) {
            ItemStack candidate = player.getInventory().getStack(slot);
            if (candidate != hammerStack && isUpgradeable(candidate)) {
                return candidate;
            }
        }
        return ItemStack.EMPTY;
    }

    // =========================================================================
    // Interação principal do Martelo Rúnico (Inspeção + Tentativa de Reforja)
    // =========================================================================

    public static ActionResult useRunicHammer(ServerPlayerEntity player, Hand hand) {
        ItemStack target = findTarget(player, hand);
        if (target.isEmpty()) {
            player.sendMessage(
                    Text.literal("§c[Forja Rúnica] Segure uma arma ou armadura na mão secundária (offhand) ou na hotbar (slots 1–9)!"),
                    true
            );
            return ActionResult.SUCCESS;
        }

        if (player.isSneaking()) {
            inspectTarget(player, target);
            return ActionResult.SUCCESS;
        }

        return attemptReforge(player, target);
    }

    public static void inspectTarget(ServerPlayerEntity player, ItemStack target) {
        int currentLevel = getReforgeLevel(target);
        TargetKind kind = classify(target);
        String curColor = TIER_COLORS[currentLevel];
        String curName = TIER_NAMES[currentLevel];

        player.sendMessage(Text.literal("§6§l=== ⚒ INSPEÇÃO DA FORJA RÚNICA ==="), false);
        MutableText headerLine = Text.literal("§7Alvo: §f")
                .append(target.getName().copy())
                .append(Text.literal(" §7| Atual: " + curColor + "+" + currentLevel + "/5 (" + curName + ")"));
        player.sendMessage(headerLine, false);

        if (currentLevel >= MAX_LEVEL) {
            player.sendMessage(Text.literal("§d✦ Este equipamento já atingiu o nível máximo: §d§l+5 MÍTICO§d!"), false);
            player.sendMessage(Text.literal("§e✦ Bônus Atual: §f" + formatBonusSummary(kind, currentLevel)), false);
            return;
        }

        ReforgeStep step = getNextStep(currentLevel);
        double runesmithBonus = getRunesmithBonus(player);
        double effectiveRate = Math.min(100.0, step.successRate() + runesmithBonus);
        int haveXp = getPlayerExperience(player);
        int haveOre = countItem(player, step.oreItem(), target);
        int haveDrop = countItem(player, step.dropItem(), target);
        boolean creative = player.isCreative();

        String xpColor = (creative || haveXp >= step.xpCost()) ? "§a" : "§c";
        String oreColor = (creative || haveOre >= step.oreCount()) ? "§a" : "§c";
        String dropColor = (creative || haveDrop >= step.dropCount()) ? "§a" : "§c";
        String bonusNote = runesmithBonus > 0.0
                ? " §a(+" + formatPercent(runesmithBonus) + "% Bênção do Forjador)"
                : "";

        player.sendMessage(Text.literal(
                "§7Próximo Nível: " + step.tierColor() + "+" + step.toLevel() + " (" + step.tierName() + ")"
                        + " §7| §eChance de Acerto: §f" + formatPercent(effectiveRate) + "%" + bonusNote
        ), false);
        player.sendMessage(Text.literal(
                "§b✦ XP Necessário: " + xpColor + haveXp + "/" + step.xpCost() + " XP"
                        + (creative ? " §d(Criativo)" : "")
        ), false);
        player.sendMessage(Text.literal(
                "§6✦ Minério/Barra: " + oreColor + haveOre + "/" + step.oreCount() + "× §f" + step.oreLabel()
        ), false);
        player.sendMessage(Text.literal(
                "§5✦ Drop de Exploração: " + dropColor + haveDrop + "/" + step.dropCount() + "× §f" + step.dropLabel()
                        + " §7(" + step.dropSource() + ")"
        ), false);
        player.sendMessage(Text.literal(
                "§a▲ Bônus em +" + step.toLevel() + ": §f" + formatBonusSummary(kind, step.toLevel())
        ), false);
        player.sendMessage(Text.literal(
                "§7Use o Martelo sem agachar para forjar §8(em caso de falha, o item permanece intacto)."
        ), false);

        player.getServerWorld().playSound(
                null, player.getBlockPos(),
                SoundEvents.BLOCK_AMETHYST_BLOCK_CHIME, SoundCategory.PLAYERS,
                0.7f, 1.25f
        );
    }

    private static ActionResult attemptReforge(ServerPlayerEntity player, ItemStack target) {
        int currentLevel = getReforgeLevel(target);
        if (currentLevel >= MAX_LEVEL) {
            player.sendMessage(Text.literal("§d✦ Este equipamento já está no máximo: §d§l+5 MÍTICO§d!"), true);
            return ActionResult.SUCCESS;
        }

        ReforgeStep step = getNextStep(currentLevel);
        boolean creative = player.isCreative();
        Item oreItem = step.oreItem();
        Item dropItem = step.dropItem();

        if (!creative) {
            int currentXp = getPlayerExperience(player);
            if (currentXp < step.xpCost()) {
                int missing = step.xpCost() - currentXp;
                player.sendMessage(Text.literal(
                        "§c✖ XP insuficiente para reforja +" + step.fromLevel() + " → +" + step.toLevel()
                                + "! Necessário: §f" + step.xpCost() + " XP §c| Atual: §f" + currentXp
                                + " XP §7(faltam " + missing + " XP)."
                ), false);
                player.getServerWorld().playSound(null, player.getBlockPos(), SoundEvents.ENTITY_VILLAGER_NO, SoundCategory.PLAYERS, 0.8f, 1.0f);
                return ActionResult.FAIL;
            }

            int haveOre = countItem(player, oreItem, target);
            int haveDrop = countItem(player, dropItem, target);
            if (haveOre < step.oreCount() || haveDrop < step.dropCount()) {
                String oreColor = haveOre >= step.oreCount() ? "§a" : "§c";
                String dropColor = haveDrop >= step.dropCount() ? "§a" : "§c";
                player.sendMessage(Text.literal(
                        "§c✖ Materiais insuficientes para reforja +" + step.fromLevel() + " → +" + step.toLevel()
                                + " (" + step.tierName() + "):"
                ), false);
                player.sendMessage(Text.literal(
                        "§7 • Minério/Barra: " + oreColor + haveOre + "/" + step.oreCount() + "× §f" + step.oreLabel()
                ), false);
                player.sendMessage(Text.literal(
                        "§7 • Drop: " + dropColor + haveDrop + "/" + step.dropCount() + "× §f" + step.dropLabel()
                                + " §7(" + step.dropSource() + ")"
                ), false);
                player.getServerWorld().playSound(null, player.getBlockPos(), SoundEvents.ENTITY_VILLAGER_NO, SoundCategory.PLAYERS, 0.8f, 1.0f);
                return ActionResult.FAIL;
            }

            // Consome XP e materiais antes da rolagem
            player.addExperience(-step.xpCost());
            consumeItem(player, oreItem, step.oreCount(), target);
            consumeItem(player, dropItem, step.dropCount(), target);
        }

        ServerWorld sw = player.getServerWorld();
        ModNetworking.broadcastPlayerAnim(player, "forge_strike");

        double runesmithBonus = getRunesmithBonus(player);
        double effectiveRate = Math.min(100.0, step.successRate() + runesmithBonus);
        boolean success = player.getRandom().nextDouble() * 100.0 < effectiveRate;

        if (success) {
            applyUpgradeSuccess(target, step);
            player.getInventory().markDirty();

            sw.playSound(null, player.getBlockPos(), SoundEvents.BLOCK_ANVIL_USE, SoundCategory.PLAYERS, 1.0f, 1.15f);
            sw.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_PLAYER_LEVELUP, SoundCategory.PLAYERS, 0.85f, 1.2f);
            sw.spawnParticles(ParticleTypes.HAPPY_VILLAGER, player.getX(), player.getY() + 1.2, player.getZ(), 22, 0.65, 0.65, 0.65, 0.08);
            sw.spawnParticles(ParticleTypes.TOTEM_OF_UNDYING, player.getX(), player.getY() + 1.2, player.getZ(), 28, 0.55, 0.7, 0.55, 0.14);

            TargetKind kind = classify(target);
            MutableText msg = Text.literal("§a✔ Reforja bem-sucedida! ")
                    .append(target.getName().copy())
                    .append(Text.literal(
                            " §7(+" + step.fromLevel() + " → " + step.tierColor() + "+" + step.toLevel() + " " + step.tierName()
                                    + "§7, chance " + formatPercent(effectiveRate) + "%) §e["
                                    + formatBonusSummary(kind, step.toLevel()) + "]"
                    ));
            player.sendMessage(msg, false);
        } else {
            // Falha justa: NÃO destrói nem reduz o nível do item!
            player.getInventory().markDirty();

            sw.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_ITEM_BREAK, SoundCategory.PLAYERS, 0.9f, 0.85f);
            sw.playSound(null, player.getBlockPos(), SoundEvents.BLOCK_ANVIL_LAND, SoundCategory.PLAYERS, 0.7f, 0.75f);
            sw.spawnParticles(ParticleTypes.SMOKE, player.getX(), player.getY() + 1.1, player.getZ(), 20, 0.5, 0.5, 0.5, 0.05);
            sw.spawnParticles(ParticleTypes.LARGE_SMOKE, player.getX(), player.getY() + 1.1, player.getZ(), 12, 0.45, 0.5, 0.45, 0.04);

            player.sendMessage(Text.literal(
                    "§c✖ Falha na forja! (+" + step.fromLevel() + " → +" + step.toLevel()
                            + ", chance " + formatPercent(effectiveRate)
                            + "%). XP e materiais consumidos, mas seu item está intacto."
            ), false);
        }

        return ActionResult.SUCCESS;
    }

    public static double getRunesmithBonus(ServerPlayerEntity player) {
        if (player == null || player.getServer() == null) {
            return 0.0;
        }
        PlayerRpgData data = RpgStateManager.get(player.getServer()).getOrCreatePlayer(player.getUuid());
        return data.getTreeRank(SkillTree.Node.RUNESMITH_BLESSING) * 4.0;
    }

    // =========================================================================
    // Aplicação de atributos, NBT, nome e lore no item reforjado
    // =========================================================================

    private static void applyUpgradeSuccess(ItemStack target, ReforgeStep step) {
        int nextLevel = step.toLevel();
        TargetKind kind = classify(target);

        // 1) Persistência em DataComponentTypes.CUSTOM_DATA ("aetheria_reforge")
        NbtComponent existing = target.get(DataComponentTypes.CUSTOM_DATA);
        NbtCompound tag = existing != null ? existing.copyNbt() : new NbtCompound();
        tag.putInt(NBT_KEY, nextLevel);
        tag.remove(LEGACY_NBT_KEY);
        target.set(DataComponentTypes.CUSTOM_DATA, NbtComponent.of(tag));

        // 2) Prefixo limpo de nome preservando tradução do item base
        MutableText displayName = Text.literal(step.tierColor() + "[+" + nextLevel + "] ")
                .append(target.getItem().getName(target).copy().styled(s -> s.withItalic(false)))
                .append(Text.literal(" " + step.tierColor() + "[" + step.tierName() + "]"))
                .styled(s -> s.withItalic(false));
        target.set(DataComponentTypes.CUSTOM_NAME, displayName);

        // 3) Atributos reais preservando todos os atributos base do item
        if (kind == TargetKind.ARMOR) {
            applyArmorAttributes(target, nextLevel);
        } else {
            applyWeaponAttributes(target, nextLevel);
        }

        // 4) LoreComponent (itens sem appendTooltip dinâmico recebem resumo completo na Lore)
        updateLoreComponent(target, kind, step);
    }

    private static void applyWeaponAttributes(ItemStack target, int level) {
        AttributeModifiersComponent baseMods = target.getOrDefault(
                DataComponentTypes.ATTRIBUTE_MODIFIERS,
                AttributeModifiersComponent.DEFAULT
        );
        AttributeModifiersComponent.Builder builder = AttributeModifiersComponent.builder();
        for (AttributeModifiersComponent.Entry entry : baseMods.modifiers()) {
            if (!entry.modifier().id().equals(WEAPON_DAMAGE_MODIFIER_ID)) {
                builder.add(entry.attribute(), entry.modifier(), entry.slot());
            }
        }
        builder.add(
                EntityAttributes.ATTACK_DAMAGE,
                new EntityAttributeModifier(
                        WEAPON_DAMAGE_MODIFIER_ID,
                        getWeaponDamageBonus(level),
                        EntityAttributeModifier.Operation.ADD_VALUE
                ),
                AttributeModifierSlot.MAINHAND
        );
        target.set(DataComponentTypes.ATTRIBUTE_MODIFIERS, builder.build());
    }

    private static void applyArmorAttributes(ItemStack target, int level) {
        AttributeModifierSlot armorSlot = resolveArmorSlot(target);
        String slotKey = armorSlot.asString();
        Identifier armorModId = AetheriaMod.id(ARMOR_DEFENSE_PREFIX + slotKey);
        Identifier toughnessModId = AetheriaMod.id(ARMOR_TOUGHNESS_PREFIX + slotKey);

        AttributeModifiersComponent baseMods = target.getOrDefault(
                DataComponentTypes.ATTRIBUTE_MODIFIERS,
                AttributeModifiersComponent.DEFAULT
        );
        AttributeModifiersComponent.Builder builder = AttributeModifiersComponent.builder();
        for (AttributeModifiersComponent.Entry entry : baseMods.modifiers()) {
            Identifier id = entry.modifier().id();
            boolean isOurReforgeMod = AetheriaMod.MOD_ID.equals(id.getNamespace())
                    && (id.getPath().startsWith(ARMOR_DEFENSE_PREFIX)
                    || id.getPath().startsWith(ARMOR_TOUGHNESS_PREFIX)
                    || id.equals(WEAPON_DAMAGE_MODIFIER_ID));
            if (!isOurReforgeMod) {
                builder.add(entry.attribute(), entry.modifier(), entry.slot());
            }
        }

        builder.add(
                EntityAttributes.ARMOR,
                new EntityAttributeModifier(
                        armorModId,
                        getArmorDefenseBonus(level),
                        EntityAttributeModifier.Operation.ADD_VALUE
                ),
                armorSlot
        );

        double toughnessBonus = getArmorToughnessBonus(level);
        if (toughnessBonus > 0.0) {
            builder.add(
                    EntityAttributes.ARMOR_TOUGHNESS,
                    new EntityAttributeModifier(
                            toughnessModId,
                            toughnessBonus,
                            EntityAttributeModifier.Operation.ADD_VALUE
                    ),
                    armorSlot
            );
        }

        target.set(DataComponentTypes.ATTRIBUTE_MODIFIERS, builder.build());
    }

    public static AttributeModifierSlot resolveArmorSlot(ItemStack stack) {
        if (stack.getItem() instanceof CustomArmorItem customArmor) {
            return AttributeModifierSlot.forEquipmentSlot(customArmor.getEquipmentType().getEquipmentSlot());
        }
        EquippableComponent equippable = stack.get(DataComponentTypes.EQUIPPABLE);
        if (equippable != null) {
            return AttributeModifierSlot.forEquipmentSlot(equippable.slot());
        }
        return AttributeModifierSlot.ARMOR;
    }

    private static boolean hasDynamicReforgeTooltip(ItemStack stack) {
        Item item = stack.getItem();
        if (item instanceof CustomArmorItem
                || item instanceof RangedWeapons.RangedStaffItem
                || item instanceof RangedWeapons.BardInstrumentItem
                || item instanceof RangedWeapons.AetheriaBowItem) {
            return true;
        }
        // Espadas e Machados registrados em ModItems (ReforgeableSwordItem / ReforgeableAxeItem) chamam appendUpgradeTooltip
        Identifier id = Registries.ITEM.getId(item);
        return AetheriaMod.MOD_ID.equals(id.getNamespace()) && (item instanceof SwordItem || item instanceof AxeItem);
    }

    private static void updateLoreComponent(ItemStack target, TargetKind kind, ReforgeStep step) {
        int level = step.toLevel();
        if (hasDynamicReforgeTooltip(target)) {
            // Selo limpo de forja sem duplicar as linhas dinâmicas de appendUpgradeTooltip
            target.set(DataComponentTypes.LORE, new LoreComponent(List.of(
                    Text.literal("§7✦ Forjado no Martelo Rúnico: " + step.tierColor() + "+" + level + " " + step.tierName())
            )));
            return;
        }

        List<Text> lore = new ArrayList<>();
        lore.add(Text.literal("§6Reforja: " + step.tierColor() + "+" + level + "/" + MAX_LEVEL + " §7(" + step.tierName() + ")"));
        lore.add(Text.literal("§e✦ Bônus Rúnico: §f" + formatBonusSummary(kind, level)));
        ReforgeStep next = getNextStep(level);
        if (next != null) {
            lore.add(Text.literal(formatNextPreviewLine(next)));
        } else {
            lore.add(Text.literal("§d✦ Nível Máximo (+5 MÍTICO)"));
        }
        target.set(DataComponentTypes.LORE, new LoreComponent(lore));
    }

    // =========================================================================
    // Tooltips padronizados para Armaduras, Armas e Martelo Rúnico
    // =========================================================================

    public static void appendUpgradeTooltip(ItemStack stack, List<Text> tooltip) {
        TargetKind kind = classify(stack);
        if (kind == TargetKind.NONE) {
            return;
        }
        int level = getReforgeLevel(stack);
        String color = TIER_COLORS[level];
        String tierName = TIER_NAMES[level];

        if (level > 0) {
            tooltip.add(Text.literal("§6Reforja: " + color + "+" + level + "/" + MAX_LEVEL + " §7(" + tierName + ")"));
            tooltip.add(Text.literal("§e✦ Bônus Rúnico: §f" + formatBonusSummary(kind, level)));
        } else {
            tooltip.add(Text.literal("§6Reforja: §7+0/" + MAX_LEVEL + " §8(Sem reforja)"));
        }

        ReforgeStep next = getNextStep(level);
        if (next != null) {
            tooltip.add(Text.literal(formatNextPreviewLine(next)));
        } else {
            tooltip.add(Text.literal("§d✦ Forja no Nível Máximo (+5 MÍTICO)!"));
        }
    }

    public static void appendHammerTooltip(List<Text> tooltip) {
        tooltip.add(Text.literal("§6⚒ Forja Rúnica Progressiva §e(+0 → +5 MÍTICO)"));
        tooltip.add(Text.literal("§e• Armas: §f+2 Dano/nível §7| §bArmaduras: §f+1 Armadura/nível §7(+0,5 Resist. em +3..+5)"));
        tooltip.add(Text.literal("§7• Custo: §bXP progressivo (100→850) §7+ §6Minérios §7+ §5Drops de monstros"));
        tooltip.add(Text.literal("§7• Chance: §a95% §7→ §980% §7→ §565% §7→ §645% §7→ §d28% §8(falha não destrói o item)"));
        tooltip.add(Text.literal("§e• Usar: §fForja arma/armadura na Offhand ou Hotbar (slots 1–9)"));
        tooltip.add(Text.literal("§b• Agachar + Usar = ver requisitos exatos (XP, materiais e %)"));
    }

    private static String formatNextPreviewLine(ReforgeStep next) {
        return "§7Próx. (+" + next.toLevel() + " · " + formatPercent(next.successRate()) + "%): §b"
                + next.xpCost() + " XP §7+ §6" + next.oreCount() + "× " + next.oreLabel()
                + " §7+ §5" + next.dropCount() + "× " + next.dropLabel();
    }

    private static String formatBonusSummary(TargetKind kind, int level) {
        if (kind == TargetKind.ARMOR) {
            double armor = getArmorDefenseBonus(level);
            double tough = getArmorToughnessBonus(level);
            if (tough > 0.0) {
                return String.format(Locale.ROOT, "+%.0f Armadura, +%.1f Resistência", armor, tough);
            }
            return String.format(Locale.ROOT, "+%.0f Armadura", armor);
        }
        double dmg = getWeaponDamageBonus(level);
        if (kind == TargetKind.RANGED_WEAPON) {
            return String.format(Locale.ROOT, "+%.0f Dano (Corpo-a-Corpo e Alcance)", dmg);
        }
        return String.format(Locale.ROOT, "+%.0f Dano de Ataque", dmg);
    }

    private static String formatPercent(double value) {
        if (Math.abs(value - Math.rint(value)) < 0.001) {
            return String.valueOf((int) Math.rint(value));
        }
        return String.format(Locale.ROOT, "%.1f", value);
    }

    // =========================================================================
    // Helpers de XP e Inventário
    // =========================================================================

    public static int getPlayerExperience(PlayerEntity player) {
        int fromBar = getExperienceForLevel(player.experienceLevel)
                + Math.round(player.experienceProgress * player.getNextLevelExperience());
        if (player.experienceLevel > 0 || player.experienceProgress > 0.0f) {
            return Math.max(0, fromBar);
        }
        return Math.max(0, player.totalExperience);
    }

    public static int getExperienceForLevel(int level) {
        if (level <= 0) {
            return 0;
        }
        if (level <= 16) {
            return level * level + 6 * level;
        }
        if (level <= 31) {
            return (int) Math.round(2.5 * level * level - 40.5 * level + 360.0);
        }
        return (int) Math.round(4.5 * level * level - 162.5 * level + 2220.0);
    }

    public static int countItem(ServerPlayerEntity player, Item item, ItemStack exclude) {
        int total = 0;
        PlayerInventory inv = player.getInventory();
        for (int i = 0; i < inv.size(); i++) {
            ItemStack stack = inv.getStack(i);
            if (!stack.isEmpty() && stack != exclude && stack.isOf(item)) {
                total += stack.getCount();
            }
        }
        return total;
    }

    public static void consumeItem(ServerPlayerEntity player, Item item, int amount, ItemStack exclude) {
        int remaining = amount;
        PlayerInventory inv = player.getInventory();
        for (int i = 0; i < inv.size() && remaining > 0; i++) {
            ItemStack stack = inv.getStack(i);
            if (!stack.isEmpty() && stack != exclude && stack.isOf(item)) {
                int take = Math.min(remaining, stack.getCount());
                stack.decrement(take);
                remaining -= take;
            }
        }
        inv.markDirty();
    }
}
