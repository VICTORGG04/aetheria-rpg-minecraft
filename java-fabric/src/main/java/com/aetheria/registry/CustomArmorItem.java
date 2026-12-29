package com.aetheria.registry;

import com.aetheria.AetheriaMod;
import com.aetheria.rpg.ReforgeSystem;
import net.minecraft.item.ArmorItem;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.equipment.ArmorMaterial;
import net.minecraft.item.equipment.EquipmentAsset;
import net.minecraft.item.equipment.EquipmentAssetKeys;
import net.minecraft.item.equipment.EquipmentType;
import net.minecraft.item.tooltip.TooltipType;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.entry.RegistryEntry;
import net.minecraft.registry.tag.TagKey;
import net.minecraft.sound.SoundEvent;
import net.minecraft.text.Text;

import java.util.EnumMap;
import java.util.List;
import java.util.Map;

/**
 * Armadura customizada de Aetheria RPG vinculada ao EquipmentAsset 1.21.4
 * e com tooltips padronizados em Português exibindo bônus, desvantagens e efeito de conjunto.
 */
public class CustomArmorItem extends ArmorItem {

    private final EquipmentType equipmentType;
    private final ArmorSetInfo setInfo;

    public CustomArmorItem(ArmorMaterial material, EquipmentType type, Settings settings, ArmorSetInfo setInfo) {
        super(material, type, settings);
        this.equipmentType = type;
        this.setInfo = setInfo;
    }

    public EquipmentType getEquipmentType() {
        return this.equipmentType;
    }

    public ArmorSetInfo getSetInfo() {
        return this.setInfo;
    }

    public String getSetId() {
        return this.setInfo.setId();
    }

    public String getSetFamily() {
        return this.setInfo.family();
    }

    public int getTier() {
        return this.setInfo.tier();
    }

    @Override
    public boolean hasGlint(ItemStack stack) {
        return super.hasGlint(stack) || ReforgeSystem.getLevel(stack) >= 4;
    }

    @Override
    public void appendTooltip(ItemStack stack, TooltipContext context, List<Text> tooltip, TooltipType type) {
        super.appendTooltip(stack, context, tooltip, type);
        String tierSuffix = switch (this.setInfo.tier()) {
            case 1 -> " §7[Tier I]";
            case 2 -> " §b[Tier II]";
            case 3 -> " §6[Tier III]";
            default -> "";
        };
        tooltip.add(Text.literal("§7Conjunto: §f" + this.setInfo.displayName() + tierSuffix));
        tooltip.add(Text.literal("§a▲ Bônus: §f" + this.setInfo.buffs()));
        tooltip.add(Text.literal("§c▼ Desvantagem: §f" + this.setInfo.debuffs()));
        if (this.setInfo.requiredPieces() <= 1) {
            tooltip.add(Text.literal("§6★ Conjunto Completo (1 peça): §e" + this.setInfo.fullSetSummary()));
        } else {
            tooltip.add(Text.literal("§6★ Conjunto Completo (" + this.setInfo.requiredPieces() + " peças): §e" + this.setInfo.fullSetSummary()));
        }
        ReforgeSystem.appendUpgradeTooltip(stack, tooltip);
    }

    /**
     * Cria um ArmorMaterial nativo MC 1.21.4 apontando para assets/aetheria/equipment/<setId>.json.
     */
    public static ArmorMaterial buildMaterial(
            String setId,
            int durability,
            int helmetDefense,
            int chestDefense,
            int leggingsDefense,
            int bootsDefense,
            int enchantability,
            RegistryEntry<SoundEvent> equipSound,
            float toughness,
            float knockbackResistance,
            TagKey<Item> repairIngredient
    ) {
        Map<EquipmentType, Integer> defenseMap = new EnumMap<>(EquipmentType.class);
        defenseMap.put(EquipmentType.BOOTS, bootsDefense);
        defenseMap.put(EquipmentType.LEGGINGS, leggingsDefense);
        defenseMap.put(EquipmentType.CHESTPLATE, chestDefense);
        defenseMap.put(EquipmentType.HELMET, helmetDefense);
        defenseMap.put(EquipmentType.BODY, chestDefense);

        RegistryKey<EquipmentAsset> assetKey = RegistryKey.of(EquipmentAssetKeys.REGISTRY_KEY, AetheriaMod.id(setId));
        return new ArmorMaterial(
                durability,
                defenseMap,
                enchantability,
                equipSound,
                toughness,
                knockbackResistance,
                repairIngredient,
                assetKey
        );
    }

    public record ArmorSetInfo(
            String setId,
            String family,
            String displayName,
            int tier,
            int requiredPieces,
            String buffs,
            String debuffs,
            String fullSetSummary
    ) {
    }
}
