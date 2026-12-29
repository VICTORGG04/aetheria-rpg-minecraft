package com.aetheria.registry;

import com.aetheria.AetheriaMod;
import net.minecraft.component.DataComponentTypes;
import net.minecraft.component.type.ContainerComponent;
import net.minecraft.component.type.FoodComponent;
import net.minecraft.component.type.NbtComponent;
import net.minecraft.entity.ItemEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.inventory.Inventory;
import net.minecraft.inventory.SimpleInventory;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.item.tooltip.TooltipType;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.screen.CraftingScreenHandler;
import net.minecraft.screen.GenericContainerScreenHandler;
import net.minecraft.screen.ScreenHandlerContext;
import net.minecraft.screen.ScreenHandlerType;
import net.minecraft.screen.SimpleNamedScreenHandlerFactory;
import net.minecraft.screen.slot.SlotActionType;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.util.Identifier;
import net.minecraft.util.collection.DefaultedList;
import net.minecraft.util.math.Box;
import net.minecraft.world.World;

import java.util.ArrayList;
import java.util.List;
import java.util.Set;

/**
 * Native Sophisticated Backpacks system for Aetheria RPG v4.4 (MC 1.21.4).
 *
 * - 5 tiered backpacks (27 / 36 / 45 / 54 / 54+Fireproof+Built-in Magnet)
 * - 3 upgrade modules (Magnet, Auto-Feeding, Portable Crafting)
 * - Clean MC 1.21.4 persistence via DataComponentTypes.CONTAINER + CUSTOM_DATA
 * - Dupe-proof GenericContainerScreenHandler subclass blocking nested/moved backpacks
 * - Periodic server tick (every 15 ticks) for Magnet & Auto-Feeding
 */
public final class BackpackItems {

    public static final String NBT_MAGNET = "magnet";
    public static final String NBT_MAGNET_ENABLED = "magnet_enabled";
    public static final String NBT_FEEDING = "feeding";
    public static final String NBT_CRAFTING = "crafting";

    public static final int OFFHAND_REF = -1;
    private static final double MAGNET_RADIUS = 5.5;
    private static final int FEEDING_HUNGER_THRESHOLD = 14;
    private static final int MAX_MAGNET_PULLS_PER_TICK = 8;

    private static final Set<Item> UNSAFE_AUTO_FOODS = Set.of(
            Items.ROTTEN_FLESH,
            Items.SPIDER_EYE,
            Items.PUFFERFISH,
            Items.POISONOUS_POTATO,
            Items.CHORUS_FRUIT,
            Items.SUSPICIOUS_STEW
    );

    public static Item BACKPACK_LEATHER;
    public static Item BACKPACK_IRON;
    public static Item BACKPACK_GOLD;
    public static Item BACKPACK_DIAMOND;
    public static Item BACKPACK_NETHERITE;

    public static Item MAGNET_UPGRADE;
    public static Item FEEDING_UPGRADE;
    public static Item CRAFTING_UPGRADE;

    private BackpackItems() {
    }

    public enum BackpackTier {
        LEATHER("leather", "backpack_leather", 3, ScreenHandlerType.GENERIC_9X3, false, false, "§6", 1),
        IRON("iron", "backpack_iron", 4, ScreenHandlerType.GENERIC_9X4, false, false, "§f", 2),
        GOLD("gold", "backpack_gold", 5, ScreenHandlerType.GENERIC_9X5, false, false, "§e", 3),
        DIAMOND("diamond", "backpack_diamond", 6, ScreenHandlerType.GENERIC_9X6, false, false, "§b", 4),
        NETHERITE("netherite", "backpack_netherite", 6, ScreenHandlerType.GENERIC_9X6, true, true, "§5", 5);

        public final String tierKey;
        public final String itemId;
        public final int rows;
        public final ScreenHandlerType<GenericContainerScreenHandler> handlerType;
        public final boolean fireproof;
        public final boolean builtInMagnet;
        public final String colorCode;
        public final int rank;
        private final Identifier entityTexture;

        BackpackTier(
                String tierKey,
                String itemId,
                int rows,
                ScreenHandlerType<GenericContainerScreenHandler> handlerType,
                boolean fireproof,
                boolean builtInMagnet,
                String colorCode,
                int rank
        ) {
            this.tierKey = tierKey;
            this.itemId = itemId;
            this.rows = rows;
            this.handlerType = handlerType;
            this.fireproof = fireproof;
            this.builtInMagnet = builtInMagnet;
            this.colorCode = colorCode;
            this.rank = rank;
            this.entityTexture = AetheriaMod.id("textures/entity/backpack/" + tierKey + ".png");
        }

        public int slotCount() {
            return this.rows * 9;
        }

        public Identifier getEntityTexture() {
            return this.entityTexture;
        }
    }

    public enum UpgradeType {
        MAGNET(NBT_MAGNET, "§bMódulo Ímã", "Puxa itens caídos em até 5,5 blocos direto para a mochila"),
        FEEDING(NBT_FEEDING, "§aMódulo Auto-Alimentação", "Alimenta automaticamente quando sua fome for ≤ 14"),
        CRAFTING(NBT_CRAFTING, "§6Módulo Mesa Portátil", "Agachar + Clique Direito na mochila abre Bancada 3×3");

        public final String nbtKey;
        public final String displayName;
        public final String description;

        UpgradeType(String nbtKey, String displayName, String description) {
            this.nbtKey = nbtKey;
            this.displayName = displayName;
            this.description = description;
        }
    }

    public static void register() {
        BACKPACK_LEATHER = registerBackpack(BackpackTier.LEATHER);
        BACKPACK_IRON = registerBackpack(BackpackTier.IRON);
        BACKPACK_GOLD = registerBackpack(BackpackTier.GOLD);
        BACKPACK_DIAMOND = registerBackpack(BackpackTier.DIAMOND);
        BACKPACK_NETHERITE = registerBackpack(BackpackTier.NETHERITE);

        MAGNET_UPGRADE = ModItems.registerExternal(
                "backpack_magnet_upgrade",
                s -> new BackpackUpgradeItem(s.maxCount(16), UpgradeType.MAGNET)
        );
        FEEDING_UPGRADE = ModItems.registerExternal(
                "backpack_feeding_upgrade",
                s -> new BackpackUpgradeItem(s.maxCount(16), UpgradeType.FEEDING)
        );
        CRAFTING_UPGRADE = ModItems.registerExternal(
                "backpack_crafting_upgrade",
                s -> new BackpackUpgradeItem(s.maxCount(16), UpgradeType.CRAFTING)
        );
    }

    private static Item registerBackpack(BackpackTier tier) {
        return ModItems.registerExternal(tier.itemId, settings -> {
            Item.Settings s = settings.maxCount(1);
            if (tier.fireproof) {
                s.fireproof();
            }
            return new BackpackItem(s, tier);
        });
    }

    // =========================================================================
    // DataComponentTypes.CONTAINER & CUSTOM_DATA Helpers
    // =========================================================================

    public static DefaultedList<ItemStack> loadInventory(ItemStack backpackStack, int size) {
        DefaultedList<ItemStack> stacks = DefaultedList.ofSize(size, ItemStack.EMPTY);
        if (backpackStack == null || backpackStack.isEmpty()) {
            return stacks;
        }
        ContainerComponent container = backpackStack.get(DataComponentTypes.CONTAINER);
        if (container != null) {
            container.copyTo(stacks);
        }
        return stacks;
    }

    public static void saveInventory(ItemStack backpackStack, List<ItemStack> stacks) {
        if (backpackStack == null || backpackStack.isEmpty()) {
            return;
        }
        backpackStack.set(DataComponentTypes.CONTAINER, ContainerComponent.fromStacks(stacks));
    }

    private static NbtCompound getCustomNbtCopy(ItemStack stack) {
        NbtComponent comp = stack.get(DataComponentTypes.CUSTOM_DATA);
        return comp != null ? comp.copyNbt() : new NbtCompound();
    }

    public static boolean hasMagnet(ItemStack stack) {
        if (stack == null || !(stack.getItem() instanceof BackpackItem bp)) {
            return false;
        }
        if (bp.getTier().builtInMagnet) {
            return true;
        }
        return getCustomNbtCopy(stack).getBoolean(NBT_MAGNET);
    }

    public static boolean isMagnetEnabled(ItemStack stack) {
        if (!hasMagnet(stack)) {
            return false;
        }
        NbtCompound tag = getCustomNbtCopy(stack);
        return !tag.contains(NBT_MAGNET_ENABLED) || tag.getBoolean(NBT_MAGNET_ENABLED);
    }

    public static void setMagnetEnabled(ItemStack stack, boolean enabled) {
        if (stack == null || stack.isEmpty()) {
            return;
        }
        NbtCompound tag = getCustomNbtCopy(stack);
        tag.putBoolean(NBT_MAGNET_ENABLED, enabled);
        stack.set(DataComponentTypes.CUSTOM_DATA, NbtComponent.of(tag));
    }

    public static boolean hasFeeding(ItemStack stack) {
        if (stack == null || !(stack.getItem() instanceof BackpackItem)) {
            return false;
        }
        return getCustomNbtCopy(stack).getBoolean(NBT_FEEDING);
    }

    public static boolean hasCrafting(ItemStack stack) {
        if (stack == null || !(stack.getItem() instanceof BackpackItem)) {
            return false;
        }
        return getCustomNbtCopy(stack).getBoolean(NBT_CRAFTING);
    }

    public static int countOccupiedSlots(ItemStack stack) {
        if (stack == null || stack.isEmpty()) {
            return 0;
        }
        ContainerComponent container = stack.get(DataComponentTypes.CONTAINER);
        if (container == null) {
            return 0;
        }
        int count = 0;
        for (ItemStack ignored : container.iterateNonEmpty()) {
            count++;
        }
        return count;
    }

    // =========================================================================
    // Slot Reference & Player Lookup Helpers (Client + Server safe)
    // =========================================================================

    public static ItemStack getStackByRef(PlayerInventory inv, int refSlot) {
        if (inv == null) {
            return ItemStack.EMPTY;
        }
        if (refSlot == OFFHAND_REF) {
            return inv.offHand.get(0);
        }
        if (refSlot >= 0 && refSlot < inv.main.size()) {
            return inv.main.get(refSlot);
        }
        return ItemStack.EMPTY;
    }

    /**
     * Finds the highest-tier backpack currently carried by a player (mainhand, offhand, hotbar, inventory).
     * Safe for both client (3D worn backpack renderer) and server.
     */
    public static BackpackTier findCarriedBackpackTier(PlayerEntity player) {
        if (player == null) {
            return null;
        }
        BackpackTier best = null;
        best = pickHigher(best, player.getMainHandStack());
        best = pickHigher(best, player.getOffHandStack());

        PlayerInventory inv = player.getInventory();
        for (int i = 0; i < inv.main.size(); i++) {
            best = pickHigher(best, inv.main.get(i));
        }
        return best;
    }

    private static BackpackTier pickHigher(BackpackTier current, ItemStack stack) {
        if (stack != null && stack.getItem() instanceof BackpackItem bp) {
            BackpackTier tier = bp.getTier();
            if (current == null || tier.rank > current.rank) {
                return tier;
            }
        }
        return current;
    }

    // =========================================================================
    // Opening Backpacks ([B] Keybind & Right-Click) + Portable Crafting + Upgrades
    // =========================================================================

    public static void openFirstBackpack(ServerPlayerEntity player) {
        if (player == null || !player.isAlive()) {
            return;
        }
        PlayerInventory inv = player.getInventory();

        // 1) Mainhand
        int selected = inv.selectedSlot;
        if (selected >= 0 && selected < 9 && inv.main.get(selected).getItem() instanceof BackpackItem) {
            openBackpackScreen(player, selected);
            return;
        }
        // 2) Offhand
        if (inv.offHand.get(0).getItem() instanceof BackpackItem) {
            openBackpackScreen(player, OFFHAND_REF);
            return;
        }
        // 3) Hotbar (0..8)
        for (int i = 0; i < 9; i++) {
            if (inv.main.get(i).getItem() instanceof BackpackItem) {
                openBackpackScreen(player, i);
                return;
            }
        }
        // 4) Main inventory (9..35)
        for (int i = 9; i < inv.main.size(); i++) {
            if (inv.main.get(i).getItem() instanceof BackpackItem) {
                openBackpackScreen(player, i);
                return;
            }
        }

        player.sendMessage(Text.literal("§c[Mochila] Nenhuma mochila encontrada no inventário!"), true);
    }

    public static void openBackpackScreen(ServerPlayerEntity player, int refSlot) {
        ItemStack stack = getStackByRef(player.getInventory(), refSlot);
        if (!(stack.getItem() instanceof BackpackItem bp)) {
            return;
        }
        BackpackTier tier = bp.getTier();
        Text title = stack.getName();

        player.getServerWorld().playSound(
                null,
                player.getBlockPos(),
                SoundEvents.ITEM_ARMOR_EQUIP_LEATHER.value(),
                SoundCategory.PLAYERS,
                0.75f,
                1.15f
        );

        player.openHandledScreen(new SimpleNamedScreenHandlerFactory(
                (syncId, playerInv, p) -> new BackpackScreenHandler(syncId, playerInv, refSlot, bp),
                title
        ));
    }

    public static void openPortableCrafting(ServerPlayerEntity player) {
        ServerWorld sw = player.getServerWorld();
        sw.playSound(null, player.getBlockPos(), SoundEvents.BLOCK_WOOD_PLACE, SoundCategory.PLAYERS, 0.7f, 1.25f);
        player.openHandledScreen(new SimpleNamedScreenHandlerFactory(
                (syncId, playerInv, p) -> new CraftingScreenHandler(
                        syncId,
                        playerInv,
                        ScreenHandlerContext.create(sw, player.getBlockPos())
                ) {
                    @Override
                    public boolean canUse(PlayerEntity user) {
                        return user.isAlive();
                    }
                },
                Text.literal("§6Bancada Portátil da Mochila")
        ));
    }

    private static boolean installUpgrade(
            ServerPlayerEntity player,
            ItemStack backpackStack,
            ItemStack upgradeStack,
            UpgradeType type
    ) {
        NbtCompound tag = getCustomNbtCopy(backpackStack);
        BackpackTier tier = ((BackpackItem) backpackStack.getItem()).getTier();

        if (type == UpgradeType.MAGNET && (tier.builtInMagnet || tag.getBoolean(NBT_MAGNET))) {
            player.sendMessage(Text.literal("§e[Mochila] Esta mochila já possui o " + type.displayName + "§e!"), true);
            return false;
        }
        if (type == UpgradeType.FEEDING && tag.getBoolean(NBT_FEEDING)) {
            player.sendMessage(Text.literal("§e[Mochila] Esta mochila já possui o " + type.displayName + "§e!"), true);
            return false;
        }
        if (type == UpgradeType.CRAFTING && tag.getBoolean(NBT_CRAFTING)) {
            player.sendMessage(Text.literal("§e[Mochila] Esta mochila já possui o " + type.displayName + "§e!"), true);
            return false;
        }

        tag.putBoolean(type.nbtKey, true);
        if (type == UpgradeType.MAGNET) {
            tag.putBoolean(NBT_MAGNET_ENABLED, true);
        }
        backpackStack.set(DataComponentTypes.CUSTOM_DATA, NbtComponent.of(tag));

        if (!player.isCreative()) {
            upgradeStack.decrement(1);
        }
        player.getInventory().markDirty();

        ServerWorld sw = player.getServerWorld();
        sw.playSound(null, player.getBlockPos(), SoundEvents.BLOCK_AMETHYST_BLOCK_CHIME, SoundCategory.PLAYERS, 0.95f, 1.25f);
        sw.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_EXPERIENCE_ORB_PICKUP, SoundCategory.PLAYERS, 0.65f, 1.35f);
        sw.spawnParticles(ParticleTypes.HAPPY_VILLAGER, player.getX(), player.getY() + 1.1, player.getZ(), 14, 0.45, 0.45, 0.45, 0.05);

        player.sendMessage(Text.literal("§a✦ Upgrade instalado na mochila: " + type.displayName + "§a!"), true);
        return true;
    }

    // =========================================================================
    // Periodic Tick (every 15 ticks from RpgEvents): Magnet & Auto-Feeding
    // =========================================================================

    public static void tickPlayerBackpacks(ServerPlayerEntity player) {
        if (player == null || !player.isAlive() || player.isSpectator()) {
            return;
        }
        // Avoid mutating a backpack's container component while the player has a backpack GUI open
        if (player.currentScreenHandler instanceof BackpackScreenHandler) {
            return;
        }

        PlayerInventory inv = player.getInventory();
        List<ItemStack> backpacks = new ArrayList<>();

        ItemStack offhand = inv.offHand.get(0);
        if (offhand.getItem() instanceof BackpackItem) {
            backpacks.add(offhand);
        }
        for (int i = 0; i < inv.main.size(); i++) {
            ItemStack st = inv.main.get(i);
            if (st.getItem() instanceof BackpackItem) {
                backpacks.add(st);
            }
        }
        if (backpacks.isEmpty()) {
            return;
        }

        ServerWorld sw = player.getServerWorld();
        boolean fedThisTick = false;
        int magnetPulled = 0;

        for (ItemStack bpStack : backpacks) {
            BackpackItem bpItem = (BackpackItem) bpStack.getItem();
            int size = bpItem.getTier().slotCount();

            // 1) Magnet Upgrade (or built-in Netherite Magnet)
            if (magnetPulled < MAX_MAGNET_PULLS_PER_TICK && hasMagnet(bpStack) && isMagnetEnabled(bpStack)) {
                Box area = player.getBoundingBox().expand(MAGNET_RADIUS);
                List<ItemEntity> drops = sw.getEntitiesByClass(
                        ItemEntity.class,
                        area,
                        e -> e.isAlive()
                                && !e.cannotPickup()
                                && !e.getStack().isEmpty()
                                && !(e.getStack().getItem() instanceof BackpackItem)
                );

                if (!drops.isEmpty()) {
                    DefaultedList<ItemStack> contents = loadInventory(bpStack, size);
                    boolean changed = false;

                    for (ItemEntity drop : drops) {
                        if (magnetPulled >= MAX_MAGNET_PULLS_PER_TICK) {
                            break;
                        }
                        ItemStack dropStack = drop.getStack();
                        int beforeCount = dropStack.getCount();
                        ItemStack remainder = insertIntoList(contents, dropStack.copy());
                        int inserted = beforeCount - remainder.getCount();

                        if (inserted > 0) {
                            changed = true;
                            magnetPulled++;
                            sw.spawnParticles(ParticleTypes.END_ROD, drop.getX(), drop.getY() + 0.25, drop.getZ(), 3, 0.12, 0.12, 0.12, 0.02);
                            if (remainder.isEmpty()) {
                                drop.discard();
                            } else {
                                drop.setStack(remainder);
                            }
                        }
                    }

                    if (changed) {
                        saveInventory(bpStack, contents);
                        inv.markDirty();
                        sw.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_ITEM_PICKUP, SoundCategory.PLAYERS, 0.25f, 1.45f);
                    }
                }
            }

            // 2) Auto-Feeding Upgrade (when hunger <= 14)
            if (!fedThisTick && hasFeeding(bpStack) && player.getHungerManager().getFoodLevel() <= FEEDING_HUNGER_THRESHOLD) {
                DefaultedList<ItemStack> contents = loadInventory(bpStack, size);
                int foodSlot = findBestEdibleSlot(contents);
                if (foodSlot >= 0) {
                    ItemStack foodStack = contents.get(foodSlot);
                    FoodComponent food = foodStack.get(DataComponentTypes.FOOD);
                    if (food != null) {
                        ItemStack remainder = foodStack.getItem().getRecipeRemainder();
                        player.getHungerManager().eat(food);
                        foodStack.decrement(1);
                        if (foodStack.isEmpty()) {
                            contents.set(foodSlot, ItemStack.EMPTY);
                        }
                        if (!remainder.isEmpty()) {
                            ItemStack leftover = insertIntoList(contents, remainder.copy());
                            if (!leftover.isEmpty() && !inv.insertStack(leftover)) {
                                player.dropItem(leftover, false);
                            }
                        }
                        saveInventory(bpStack, contents);
                        inv.markDirty();
                        sw.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_GENERIC_EAT.value(), SoundCategory.PLAYERS, 0.65f, 1.0f);
                        fedThisTick = true;
                    }
                }
            }
        }
    }

    private static int findBestEdibleSlot(DefaultedList<ItemStack> contents) {
        int bestSlot = -1;
        int bestNutrition = -1;
        for (int i = 0; i < contents.size(); i++) {
            ItemStack st = contents.get(i);
            if (st.isEmpty() || UNSAFE_AUTO_FOODS.contains(st.getItem())) {
                continue;
            }
            FoodComponent food = st.get(DataComponentTypes.FOOD);
            if (food != null && food.nutrition() > bestNutrition) {
                bestNutrition = food.nutrition();
                bestSlot = i;
            }
        }
        return bestSlot;
    }

    private static ItemStack insertIntoList(DefaultedList<ItemStack> contents, ItemStack incoming) {
        if (incoming.isEmpty()) {
            return ItemStack.EMPTY;
        }
        // Pass 1: merge into existing partial stacks
        if (incoming.isStackable()) {
            for (int i = 0; i < contents.size() && !incoming.isEmpty(); i++) {
                ItemStack existing = contents.get(i);
                if (!existing.isEmpty()
                        && ItemStack.areItemsAndComponentsEqual(existing, incoming)
                        && existing.getCount() < existing.getMaxCount()) {
                    int space = existing.getMaxCount() - existing.getCount();
                    int move = Math.min(space, incoming.getCount());
                    existing.increment(move);
                    incoming.decrement(move);
                }
            }
        }
        // Pass 2: fill empty slots
        for (int i = 0; i < contents.size() && !incoming.isEmpty(); i++) {
            if (contents.get(i).isEmpty()) {
                int move = Math.min(incoming.getMaxCount(), incoming.getCount());
                contents.set(i, incoming.copyWithCount(move));
                incoming.decrement(move);
            }
        }
        return incoming;
    }

    // =========================================================================
    // Item Classes
    // =========================================================================

    public static final class BackpackItem extends Item {
        private final BackpackTier tier;

        public BackpackItem(Settings settings, BackpackTier tier) {
            super(settings);
            this.tier = tier;
        }

        public BackpackTier getTier() {
            return this.tier;
        }

        @Override
        public ActionResult use(World world, PlayerEntity user, Hand hand) {
            if (!world.isClient && user instanceof ServerPlayerEntity player) {
                ItemStack bpStack = player.getStackInHand(hand);

                // 1) Upgrade installation: upgrade in offhand + right-click backpack in mainhand
                if (hand == Hand.MAIN_HAND) {
                    ItemStack offhand = player.getOffHandStack();
                    if (offhand.getItem() instanceof BackpackUpgradeItem upgradeItem) {
                        installUpgrade(player, bpStack, offhand, upgradeItem.getUpgradeType());
                        return ActionResult.SUCCESS;
                    }
                }

                // 2) Sneak + Right-Click: Portable Crafting Table (if Crafting upgrade installed),
                //    or toggle Magnet ON/OFF if Magnet is installed without Crafting
                if (player.isSneaking()) {
                    if (hasCrafting(bpStack)) {
                        openPortableCrafting(player);
                        return ActionResult.SUCCESS;
                    }
                    if (hasMagnet(bpStack)) {
                        boolean nextState = !isMagnetEnabled(bpStack);
                        setMagnetEnabled(bpStack, nextState);
                        player.getServerWorld().playSound(
                                null, player.getBlockPos(),
                                SoundEvents.BLOCK_LEVER_CLICK, SoundCategory.PLAYERS,
                                0.6f, nextState ? 1.25f : 0.85f
                        );
                        player.sendMessage(
                                Text.literal("§b[Mochila] Ímã: " + (nextState ? "§aATIVADO" : "§cPAUSADO")),
                                true
                        );
                        return ActionResult.SUCCESS;
                    }
                }

                // 3) Normal Right-Click: open backpack container GUI
                int refSlot = (hand == Hand.OFF_HAND) ? OFFHAND_REF : player.getInventory().selectedSlot;
                openBackpackScreen(player, refSlot);
            }
            return ActionResult.SUCCESS;
        }

        @Override
        public void appendTooltip(ItemStack stack, TooltipContext context, List<Text> tooltip, TooltipType type) {
            super.appendTooltip(stack, context, tooltip, type);
            int occupied = countOccupiedSlots(stack);
            int total = this.tier.slotCount();
            tooltip.add(Text.literal(this.tier.colorCode + "🎒 Capacidade: §f" + occupied + "/" + total + " slots"));

            if (this.tier.fireproof) {
                tooltip.add(Text.literal("§5🔥 Resistente ao Fogo e Lava"));
            }

            List<String> upgrades = new ArrayList<>();
            if (hasMagnet(stack)) {
                String status = isMagnetEnabled(stack) ? "§aATIVO" : "§cPAUSADO";
                String tag = this.tier.builtInMagnet ? "§bÍmã Nativo [" + status + "§b]" : "§bÍmã [" + status + "§b]";
                upgrades.add(tag);
            }
            if (hasFeeding(stack)) {
                upgrades.add("§aAuto-Alimentação");
            }
            if (hasCrafting(stack)) {
                upgrades.add("§6Bancada Portátil");
            }

            if (!upgrades.isEmpty()) {
                tooltip.add(Text.literal("§7Upgrades: " + String.join(" §7· ", upgrades)));
            } else {
                tooltip.add(Text.literal("§8Upgrades: Nenhum §7(segure módulo na Offhand + Clique Direito)"));
            }

            tooltip.add(Text.literal("§e• [B] ou Clique Direito: §fAbrir Mochila"));
            if (hasCrafting(stack)) {
                tooltip.add(Text.literal("§e• Agachar + Clique Direito: §fAbrir Bancada 3×3"));
            } else if (hasMagnet(stack)) {
                tooltip.add(Text.literal("§e• Agachar + Clique Direito: §fAlternar Ímã"));
            }
        }
    }

    public static final class BackpackUpgradeItem extends Item {
        private final UpgradeType upgradeType;

        public BackpackUpgradeItem(Settings settings, UpgradeType upgradeType) {
            super(settings);
            this.upgradeType = upgradeType;
        }

        public UpgradeType getUpgradeType() {
            return this.upgradeType;
        }

        @Override
        public void appendTooltip(ItemStack stack, TooltipContext context, List<Text> tooltip, TooltipType type) {
            super.appendTooltip(stack, context, tooltip, type);
            tooltip.add(Text.literal(this.upgradeType.displayName));
            tooltip.add(Text.literal("§7" + this.upgradeType.description));
            tooltip.add(Text.literal("§eInstalar: §fSegure na Offhand + Clique Direito na Mochila"));
        }
    }

    // =========================================================================
    // Dupe-Proof BackpackScreenHandler
    // =========================================================================

    public static final class BackpackScreenHandler extends GenericContainerScreenHandler {
        private final SimpleInventory backpackInv;
        private final PlayerInventory playerInv;
        private final int ownerRefSlot;
        private final BackpackItem ownerItem;

        public BackpackScreenHandler(int syncId, PlayerInventory playerInv, int ownerRefSlot, BackpackItem ownerItem) {
            this(syncId, playerInv, ownerRefSlot, ownerItem, createSyncedInventory(playerInv, ownerRefSlot, ownerItem));
        }

        private BackpackScreenHandler(
                int syncId,
                PlayerInventory playerInv,
                int ownerRefSlot,
                BackpackItem ownerItem,
                SimpleInventory backpackInv
        ) {
            super(ownerItem.getTier().handlerType, syncId, playerInv, backpackInv, ownerItem.getTier().rows);
            this.backpackInv = backpackInv;
            this.playerInv = playerInv;
            this.ownerRefSlot = ownerRefSlot;
            this.ownerItem = ownerItem;
            this.backpackInv.addListener(this::onBackpackInventoryChanged);
        }

        private static SimpleInventory createSyncedInventory(
                PlayerInventory playerInv,
                int ownerRefSlot,
                BackpackItem ownerItem
        ) {
            int size = ownerItem.getTier().slotCount();
            SimpleInventory inv = new SimpleInventory(size);
            ItemStack ownerStack = getStackByRef(playerInv, ownerRefSlot);
            DefaultedList<ItemStack> loaded = loadInventory(ownerStack, size);
            for (int i = 0; i < size; i++) {
                inv.setStack(i, loaded.get(i));
            }
            return inv;
        }

        private void onBackpackInventoryChanged(Inventory ignored) {
            saveToOwnerStack();
        }

        private void saveToOwnerStack() {
            ItemStack ownerStack = getStackByRef(this.playerInv, this.ownerRefSlot);
            if (ownerStack.isEmpty() || ownerStack.getItem() != this.ownerItem) {
                return;
            }
            List<ItemStack> stacks = new ArrayList<>(this.backpackInv.size());
            for (int i = 0; i < this.backpackInv.size(); i++) {
                ItemStack st = this.backpackInv.getStack(i);
                // Hard safety net: never persist a nested BackpackItem
                if (st.getItem() instanceof BackpackItem) {
                    stacks.add(ItemStack.EMPTY);
                } else {
                    stacks.add(st.copy());
                }
            }
            saveInventory(ownerStack, stacks);
            this.playerInv.markDirty();
        }

        @Override
        public boolean canUse(PlayerEntity player) {
            if (player == null || !player.isAlive()) {
                return false;
            }
            ItemStack ownerStack = getStackByRef(this.playerInv, this.ownerRefSlot);
            return !ownerStack.isEmpty() && ownerStack.getItem() == this.ownerItem;
        }

        @Override
        public void onSlotClick(int slotIndex, int button, SlotActionType actionType, PlayerEntity player) {
            // Block interacting with ANY BackpackItem slot (prevents moving, dropping, swapping, or nesting)
            if (slotIndex >= 0 && slotIndex < this.slots.size()) {
                ItemStack clickedStack = this.slots.get(slotIndex).getStack();
                if (clickedStack.getItem() instanceof BackpackItem) {
                    return;
                }
            }
            // Block hotbar / offhand number-key swaps involving any BackpackItem
            if (actionType == SlotActionType.SWAP) {
                if (button >= 0 && button < 9 && player.getInventory().getStack(button).getItem() instanceof BackpackItem) {
                    return;
                }
                if (button == 40 && player.getOffHandStack().getItem() instanceof BackpackItem) {
                    return;
                }
            }
            // Block putting a BackpackItem from cursor into any slot
            if (this.getCursorStack().getItem() instanceof BackpackItem) {
                return;
            }

            super.onSlotClick(slotIndex, button, actionType, player);
            saveToOwnerStack();
        }

        @Override
        public ItemStack quickMove(PlayerEntity player, int slotIndex) {
            if (slotIndex >= 0 && slotIndex < this.slots.size()) {
                ItemStack stack = this.slots.get(slotIndex).getStack();
                if (stack.getItem() instanceof BackpackItem) {
                    return ItemStack.EMPTY;
                }
            }
            ItemStack moved = super.quickMove(player, slotIndex);
            saveToOwnerStack();
            return moved;
        }

        @Override
        public void onClosed(PlayerEntity player) {
            saveToOwnerStack();
            super.onClosed(player);
            if (!player.getWorld().isClient) {
                player.getWorld().playSound(
                        null,
                        player.getBlockPos(),
                        SoundEvents.ITEM_ARMOR_EQUIP_LEATHER.value(),
                        SoundCategory.PLAYERS,
                        0.55f,
                        0.9f
                );
            }
        }
    }
}
