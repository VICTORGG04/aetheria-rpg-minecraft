package com.aetheria.registry;

import com.aetheria.AetheriaMod;
import net.fabricmc.fabric.api.itemgroup.v1.FabricItemGroup;
import net.minecraft.item.ArmorItem;
import net.minecraft.item.AxeItem;
import net.minecraft.item.BlockItem;
import net.minecraft.item.Item;
import net.minecraft.item.ItemGroup;
import net.minecraft.item.ItemStack;
import net.minecraft.item.SpawnEggItem;
import net.minecraft.item.SwordItem;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.text.Text;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * 4 abas dedicadas e organizadas no Inventário Criativo (MC 1.21.4 — Página 2 via seta ▸),
 * cobrindo 100% dos 223 itens registrados em ModItems.ITEMS sem duplicatas nem itens faltando.
 */
public final class ModItemGroups {

    public static final RegistryKey<ItemGroup> WEAPONS_GROUP_KEY =
            RegistryKey.of(RegistryKeys.ITEM_GROUP, AetheriaMod.id("weapons"));
    public static final RegistryKey<ItemGroup> ARMOR_GROUP_KEY =
            RegistryKey.of(RegistryKeys.ITEM_GROUP, AetheriaMod.id("armor"));
    public static final RegistryKey<ItemGroup> BLOCKS_GROUP_KEY =
            RegistryKey.of(RegistryKeys.ITEM_GROUP, AetheriaMod.id("blocks"));
    public static final RegistryKey<ItemGroup> RELICS_GROUP_KEY =
            RegistryKey.of(RegistryKeys.ITEM_GROUP, AetheriaMod.id("relics"));

    public static ItemGroup WEAPONS_GROUP;
    public static ItemGroup ARMOR_GROUP;
    public static ItemGroup BLOCKS_GROUP;
    public static ItemGroup RELICS_GROUP;

    private static final Set<String> MATERIAL_IDS = Set.of(
            "aco_ingot", "adamantita_ingot", "aether_essence", "ambar",
            "ignis_ingot", "ignis_shard", "mithril_ingot", "mithril_nugget",
            "raw_aco", "raw_adamantita", "raw_mithril"
    );

    private ModItemGroups() {
    }

    public static void register() {
        List<Item> weaponsList = new ArrayList<>();
        List<Item> armorList = new ArrayList<>();
        List<Item> blocksList = new ArrayList<>();
        List<Item> relicsList = new ArrayList<>();

        for (Map.Entry<String, Item> entry : ModItems.ITEMS.entrySet()) {
            String id = entry.getKey();
            Item item = entry.getValue();

            if (item instanceof BlockItem || MATERIAL_IDS.contains(id)) {
                blocksList.add(item);
            } else if (item instanceof ArmorItem) {
                armorList.add(item);
            } else if (item instanceof SwordItem
                    || item instanceof AxeItem
                    || item instanceof RangedWeapons.RangedStaffItem
                    || item instanceof RangedWeapons.BardInstrumentItem
                    || item instanceof RangedWeapons.AetheriaBowItem
                    || "runic_hammer".equals(id)) {
                weaponsList.add(item);
            } else if (item instanceof BackpackItems.BackpackItem
                    || item instanceof BackpackItems.BackpackUpgradeItem
                    || item instanceof SpawnEggItem) {
                relicsList.add(item);
            } else {
                relicsList.add(item);
            }
        }

        WEAPONS_GROUP = registerGroup(WEAPONS_GROUP_KEY, "itemGroup.aetheria.weapons", "celestial_blade", weaponsList);
        ARMOR_GROUP = registerGroup(ARMOR_GROUP_KEY, "itemGroup.aetheria.armor", "mithril_chestplate", armorList);
        BLOCKS_GROUP = registerGroup(BLOCKS_GROUP_KEY, "itemGroup.aetheria.blocks", "soul_magma_crystal", blocksList);
        RELICS_GROUP = registerGroup(RELICS_GROUP_KEY, "itemGroup.aetheria.relics", "dimensional_compass", relicsList);

        int totalItems = ModItems.ITEMS.size();
        int itemsInTabs = weaponsList.size() + armorList.size() + blocksList.size() + relicsList.size();
        int missing = totalItems - itemsInTabs;

        AetheriaMod.LOGGER.info(
                "Abas Criativas Aetheria registradas (4 abas): Armas={} | Armaduras={} | Blocos/Minérios={} | Relíquias/Invocação={} | totalItems={} itemsInTabs={} missing={}",
                weaponsList.size(), armorList.size(), blocksList.size(), relicsList.size(),
                totalItems, itemsInTabs, missing
        );
        if (missing != 0) {
            AetheriaMod.LOGGER.warn("Atenção: divergência nas Abas Criativas (totalItems={}, itemsInTabs={})!", totalItems, itemsInTabs);
        }
    }

    private static ItemGroup registerGroup(
            RegistryKey<ItemGroup> key,
            String translationKey,
            String iconItemId,
            List<Item> items
    ) {
        Item iconItem = ModItems.get(iconItemId);
        Item fallback = ModBlocks.PORTAL_CORE_BLOCK.asItem();
        ItemGroup group = FabricItemGroup.builder()
                .icon(() -> new ItemStack(iconItem != null ? iconItem : fallback))
                .displayName(Text.translatable(translationKey))
                .entries((displayContext, entries) -> {
                    for (Item item : items) {
                        entries.add(item);
                    }
                })
                .build();
        return Registry.register(Registries.ITEM_GROUP, key, group);
    }
}
