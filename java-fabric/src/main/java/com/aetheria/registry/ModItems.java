package com.aetheria.registry;

import com.aetheria.AetheriaMod;
import com.aetheria.entity.ModEntities;
import com.aetheria.rpg.PlayerRpgData;
import com.aetheria.rpg.ReforgeSystem;
import com.aetheria.rpg.RpgClass;
import com.aetheria.rpg.RpgEvents;
import com.aetheria.rpg.RpgStateManager;
import com.aetheria.world.DimensionArchitect;
import net.minecraft.block.Block;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.SpawnReason;
import net.minecraft.entity.effect.StatusEffect;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.entity.passive.WolfEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.AxeItem;
import net.minecraft.item.BlockItem;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.SpawnEggItem;
import net.minecraft.item.SwordItem;
import net.minecraft.item.ToolMaterial;
import net.minecraft.item.equipment.ArmorMaterial;
import net.minecraft.item.equipment.EquipmentType;
import net.minecraft.item.tooltip.TooltipType;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.registry.entry.RegistryEntry;
import net.minecraft.registry.tag.ItemTags;
import net.minecraft.registry.tag.TagKey;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvent;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Function;

public final class ModItems {

    public static final Map<String, Item> ITEMS = new LinkedHashMap<>();

    private static final String[] CLASS_SLUGS = {
            "arqueiro", "assassino", "bardo", "bruxo",
            "guerreiro", "mago", "paladino", "vampiro"
    };

    private ModItems() {
    }

    public static Item get(String name) {
        return ITEMS.get(name);
    }

    public static void register() {
        // 1) All 14 BlockItems
        for (Map.Entry<String, Block> entry : ModBlocks.BLOCKS.entrySet()) {
            String name = entry.getKey();
            Block block = entry.getValue();
            RegistryKey<Item> itemKey = RegistryKey.of(RegistryKeys.ITEM, AetheriaMod.id(name));
            Item.Settings settings = new Item.Settings()
                    .registryKey(itemKey)
                    .useBlockPrefixedTranslationKey();
            registerItem(name, itemKey, new BlockItem(block, settings));
        }

        // 2) Interactive Relics & Quick-Cast Tokens (19 items)
        registerSimple("ability_amulet", s -> new AbilityAmuletItem(s.maxCount(1)));
        registerSimple("aetheria_guide", s -> new GuideItem(s.maxCount(1)));
        registerSimple("aetheria_map", s -> new MapItem(s.maxCount(1)));
        registerSimple("ancestral_totem", s -> new BossSummonItem(s.maxCount(1), ModEntities.ANCIENT_GOLEM, "§e🗿 Golem Ancestral"));
        registerSimple("animator_orb", s -> new AnimatorOrbItem(s.maxCount(1)));
        registerSimple("class_scroll", s -> new ClassScrollItem(s.maxCount(1)));
        registerSimple("companion_charm", s -> new CompanionCharmItem(s.maxCount(1)));
        registerSimple("dimensional_compass", s -> new DimensionalCompassItem(s.maxCount(1)));
        registerSimple("eclipse_sigil", s -> new BossSummonItem(s.maxCount(1), ModEntities.ECLIPSE_ARCHON, "§5☄ Arconte do Eclipse"));
        registerSimple("performance_charm", s -> new PerformanceCharmItem(s.maxCount(1)));
        registerSimple("quick_cast_1", s -> new QuickCastItem(s.maxCount(1), 1));
        registerSimple("quick_cast_2", s -> new QuickCastItem(s.maxCount(1), 2));
        registerSimple("rift_crystal", s -> new RiftCrystalItem(s.maxCount(1)));
        registerSimple("rune_flame", s -> new RuneBuffItem(s.maxCount(16), StatusEffects.FIRE_RESISTANCE, 1200, 0, "Chama Solar"));
        registerSimple("rune_power", s -> new RuneBuffItem(s.maxCount(16), StatusEffects.STRENGTH, 600, 1, "Poder Rúnico"));
        registerSimple("rune_speed", s -> new RuneBuffItem(s.maxCount(16), StatusEffects.SPEED, 600, 1, "Velocidade Etérea"));
        registerSimple("rune_vitality", s -> new RuneBuffItem(s.maxCount(16), StatusEffects.REGENERATION, 600, 1, "Vitalidade"));
        registerSimple("runic_hammer", s -> new RunicHammerItem(s.maxCount(1)));
        registerSimple("umbral_totem", s -> new BossSummonItem(s.maxCount(1), ModEntities.SHADOW_QUEEN, "§5♛ Rainha Sombria"));

        // 3) Materials & Ingots (11 items)
        for (String mat : List.of(
                "aco_ingot", "adamantita_ingot", "aether_essence", "ambar",
                "ignis_ingot", "ignis_shard", "mithril_ingot", "mithril_nugget",
                "raw_aco", "raw_adamantita", "raw_mithril"
        )) {
            registerSimple(mat, Item::new);
        }

        // 4) Standalone Weapons (21 items: 16 melee [incl. 5 true AxeItem battle-axes] + 5 real ranged weapons)
        registerSword("aco_sword", ToolMaterial.IRON, 4.0f, -2.4f, false);
        registerSword("mithril_sword", ToolMaterial.DIAMOND, 5.0f, -2.3f, false);
        registerSword("adamantita_sword", ToolMaterial.NETHERITE, 6.0f, -2.3f, true);
        registerSword("ignis_greatsword", ToolMaterial.NETHERITE, 8.0f, -2.6f, true);
        registerSword("celestial_blade", ToolMaterial.NETHERITE, 9.0f, -2.2f, true);
        registerSword("aether_lance", ToolMaterial.NETHERITE, 7.0f, -2.3f, true);
        registerSword("runeblade", ToolMaterial.DIAMOND, 6.0f, -2.3f, false);
        registerSword("lamina_do_abismo", ToolMaterial.NETHERITE, 8.0f, -2.2f, true);
        registerAxe("machado_do_guerreiro", ToolMaterial.DIAMOND, 7.0f, -2.7f, false);
        registerAxe("aco_axe", ToolMaterial.IRON, 6.5f, -3.1f, false);
        registerAxe("mithril_axe", ToolMaterial.DIAMOND, 7.5f, -3.0f, false);
        registerAxe("adamantita_axe", ToolMaterial.NETHERITE, 8.5f, -3.0f, true);
        registerAxe("ignis_battleaxe", ToolMaterial.NETHERITE, 10.0f, -3.0f, true);
        registerSword("martelo_do_paladino", ToolMaterial.DIAMOND, 7.0f, -2.8f, false);
        registerSword("adaga_do_assassino", ToolMaterial.DIAMOND, 4.0f, -1.7f, false);
        registerSword("punhal_carmesim", ToolMaterial.DIAMOND, 5.0f, -1.8f, false);

        registerSimple("cajado_sombrio", RangedWeapons::createCajadoSombrio);
        registerSimple("mage_staff", RangedWeapons::createMageStaff);
        registerSimple("lira_do_bardo", RangedWeapons::createLiraDoBardo);
        registerSimple("varinha_simples", RangedWeapons::createVarinhaSimples);
        registerSimple("twilight_bow", RangedWeapons::createTwilightBow);

        // 5) Standalone Armor (7 custom MC 1.21.4 EquipmentAsset sets = 15 items)
        ArmorMaterial acoMat = CustomArmorItem.buildMaterial(
                "aco", 18, 2, 6, 5, 2, 10,
                SoundEvents.ITEM_ARMOR_EQUIP_IRON, 0.5f, 0.0f, ItemTags.REPAIRS_IRON_ARMOR
        );
        CustomArmorItem.ArmorSetInfo acoInfo = new CustomArmorItem.ArmorSetInfo(
                "aco", "aco", "Armadura de Aço Rochoso", 0, 3,
                "Resistência I", "Peso metálico (leve exaustão ao correr)",
                "Proteção física reforçada em aço temperado"
        );
        registerCustomArmor("aco_helmet", acoMat, EquipmentType.HELMET, false, acoInfo);
        registerCustomArmor("aco_chestplate", acoMat, EquipmentType.CHESTPLATE, false, acoInfo);
        registerCustomArmor("aco_boots", acoMat, EquipmentType.BOOTS, false, acoInfo);

        ArmorMaterial mithrilMat = CustomArmorItem.buildMaterial(
                "mithril", 34, 3, 8, 6, 3, 18,
                SoundEvents.ITEM_ARMOR_EQUIP_DIAMOND, 2.5f, 0.05f, ItemTags.REPAIRS_DIAMOND_ARMOR
        );
        CustomArmorItem.ArmorSetInfo mithrilInfo = new CustomArmorItem.ArmorSetInfo(
                "mithril", "mithril", "Armadura de Mithril", 0, 3,
                "Resistência I + Visão Noturna + +15% Regen de Mana", "Nenhuma (liga pura equilibrada)",
                "Proteção élfica luminosa sem penalidades"
        );
        registerCustomArmor("mithril_helmet", mithrilMat, EquipmentType.HELMET, false, mithrilInfo);
        registerCustomArmor("mithril_chestplate", mithrilMat, EquipmentType.CHESTPLATE, false, mithrilInfo);
        registerCustomArmor("mithril_boots", mithrilMat, EquipmentType.BOOTS, false, mithrilInfo);

        ArmorMaterial runicaMat = CustomArmorItem.buildMaterial(
                "runica", 36, 3, 8, 6, 3, 22,
                SoundEvents.ITEM_ARMOR_EQUIP_DIAMOND, 2.5f, 0.05f, ItemTags.REPAIRS_DIAMOND_ARMOR
        );
        CustomArmorItem.ArmorSetInfo runicaInfo = new CustomArmorItem.ArmorSetInfo(
                "runica", "runica", "Armadura Rúnica", 0, 3,
                "Força I + Regeneração I", "+15% custo de Mana em habilidades e cajados",
                "Runas ofensivas amplificam combate e vitalidade"
        );
        registerCustomArmor("runica_helmet", runicaMat, EquipmentType.HELMET, false, runicaInfo);
        registerCustomArmor("runica_chestplate", runicaMat, EquipmentType.CHESTPLATE, false, runicaInfo);
        registerCustomArmor("runica_boots", runicaMat, EquipmentType.BOOTS, false, runicaInfo);

        ArmorMaterial adamantitaMat = CustomArmorItem.buildMaterial(
                "adamantita", 42, 4, 9, 7, 4, 15,
                SoundEvents.ITEM_ARMOR_EQUIP_NETHERITE, 3.5f, 0.15f, ItemTags.REPAIRS_NETHERITE_ARMOR
        );
        CustomArmorItem.ArmorSetInfo adamantitaInfo = new CustomArmorItem.ArmorSetInfo(
                "adamantita", "adamantita", "Armadura de Adamantita", 0, 3,
                "Resistência II + Resistência ao Fogo", "Lentidão I (placas vulcânicas pesadas)",
                "Fortaleza impenetrável contra chamas e impacto"
        );
        registerCustomArmor("adamantita_helmet", adamantitaMat, EquipmentType.HELMET, true, adamantitaInfo);
        registerCustomArmor("adamantita_chestplate", adamantitaMat, EquipmentType.CHESTPLATE, true, adamantitaInfo);
        registerCustomArmor("adamantita_boots", adamantitaMat, EquipmentType.BOOTS, true, adamantitaInfo);

        ArmorMaterial aetherWingsMat = CustomArmorItem.buildMaterial(
                "aether_wings", 35, 2, 5, 5, 2, 20,
                SoundEvents.ITEM_ARMOR_EQUIP_ELYTRA, 1.0f, 0.0f, ItemTags.REPAIRS_DIAMOND_ARMOR
        );
        CustomArmorItem.ArmorSetInfo aetherWingsInfo = new CustomArmorItem.ArmorSetInfo(
                "aether_wings", "aether_wings", "Manto Alado de Éter", 0, 1,
                "Queda Lenta + Salto Impulsionado II + Trilha Celeste", "Menor armadura torácica (5 def)",
                "Plana suavemente com impulso aéreo contínuo"
        );
        registerCustomArmor("aether_wings_chestplate", aetherWingsMat, EquipmentType.CHESTPLATE, true, aetherWingsInfo);

        ArmorMaterial abismoMat = CustomArmorItem.buildMaterial(
                "abismo", 38, 4, 8, 6, 3, 18,
                SoundEvents.ITEM_ARMOR_EQUIP_NETHERITE, 3.0f, 0.1f, ItemTags.REPAIRS_NETHERITE_ARMOR
        );
        CustomArmorItem.ArmorSetInfo abismoInfo = new CustomArmorItem.ArmorSetInfo(
                "abismo", "abismo", "Elmo do Abismo", 0, 1,
                "Visão Noturna + Velocidade I + Aura Abissal", "Fome leve sob sol aberto",
                "Sentidos do Vazio ampliam visão e agilidade"
        );
        registerCustomArmor("elmo_do_abismo", abismoMat, EquipmentType.HELMET, true, abismoInfo);

        ArmorMaterial mantoSombrioMat = CustomArmorItem.buildMaterial(
                "manto_sombrio", 35, 2, 6, 5, 2, 18,
                SoundEvents.ITEM_ARMOR_EQUIP_LEATHER, 1.5f, 0.0f, ItemTags.REPAIRS_NETHERITE_ARMOR
        );
        CustomArmorItem.ArmorSetInfo mantoSombrioInfo = new CustomArmorItem.ArmorSetInfo(
                "manto_sombrio", "manto_sombrio", "Manto Sombrio", 0, 1,
                "Visão Noturna + Velocidade I + Invisibilidade ao agachar", "Menor armadura torácica (6 def)",
                "Manto furtivo envolve o portador em névoa sombria"
        );
        registerCustomArmor("manto_sombrio", mantoSombrioMat, EquipmentType.CHESTPLATE, true, mantoSombrioInfo);

        // 6) Class Weapons & Armor Sets (8 classes x 3 tiers x 5 pieces = 120 items; 24 custom EquipmentAsset sets)
        for (String slug : CLASS_SLUGS) {
            for (int tier = 1; tier <= 3; tier++) {
                boolean fireproof = (tier == 3);
                String setId = slug + "_" + tier;
                String prefix = setId + "_";

                // Arma da classe: 4 classes de alcance (mago, bruxo, bardo, arqueiro) + 4 classes corpo-a-corpo
                if ("mago".equals(slug) || "bruxo".equals(slug)) {
                    final String s = slug;
                    final int t = tier;
                    registerSimple(prefix + "arma", settings -> RangedWeapons.createClassStaff(s, t, settings));
                } else if ("bardo".equals(slug)) {
                    final int t = tier;
                    registerSimple(prefix + "arma", settings -> RangedWeapons.createClassBard(t, settings));
                } else if ("arqueiro".equals(slug)) {
                    final int t = tier;
                    registerSimple(prefix + "arma", settings -> RangedWeapons.createClassBow(t, settings));
                } else {
                    ToolMaterial toolMat = switch (tier) {
                        case 1 -> ToolMaterial.IRON;
                        case 2 -> ToolMaterial.DIAMOND;
                        default -> ToolMaterial.NETHERITE;
                    };
                    if ("guerreiro".equals(slug)) {
                        float axeDmg = switch (tier) {
                            case 1 -> 6.0f;
                            case 2 -> 7.5f;
                            default -> 9.0f;
                        };
                        float axeSpeed = switch (tier) {
                            case 1 -> -3.0f;
                            case 2 -> -2.9f;
                            default -> -2.8f;
                        };
                        registerAxe(prefix + "arma", toolMat, axeDmg, axeSpeed, fireproof);
                    } else {
                        float dmgBonus = switch (tier) {
                            case 1 -> 4.0f;
                            case 2 -> 6.0f;
                            default -> 8.0f;
                        };
                        float speed = ("assassino".equals(slug) || "vampiro".equals(slug)) ? -1.8f : -2.4f;
                        registerSword(prefix + "arma", toolMat, dmgBonus, speed, fireproof);
                    }
                }

                // Armadura exclusiva da classe (EquipmentAsset: aetheria:<slug>_<tier>)
                ArmorMaterial classMat = buildClassArmorMaterial(slug, tier);
                CustomArmorItem.ArmorSetInfo classInfo = buildClassArmorInfo(slug, tier);
                registerCustomArmor(prefix + "capacete", classMat, EquipmentType.HELMET, fireproof, classInfo);
                registerCustomArmor(prefix + "peitoral", classMat, EquipmentType.CHESTPLATE, fireproof, classInfo);
                registerCustomArmor(prefix + "calcas", classMat, EquipmentType.LEGGINGS, fireproof, classInfo);
                registerCustomArmor(prefix + "botas", classMat, EquipmentType.BOOTS, fireproof, classInfo);
            }
        }

        // 7) 15 Spawn Eggs (must run AFTER ModEntities.register())
        registerSpawnEgg("ancient_golem_spawn_egg", ModEntities.ANCIENT_GOLEM);
        registerSpawnEgg("ignis_overlord_spawn_egg", ModEntities.IGNIS_OVERLORD);
        registerSpawnEgg("shadow_queen_spawn_egg", ModEntities.SHADOW_QUEEN);
        registerSpawnEgg("eclipse_archon_spawn_egg", ModEntities.ECLIPSE_ARCHON);
        registerSpawnEgg("cinder_demon_spawn_egg", ModEntities.CINDER_DEMON);
        registerSpawnEgg("magma_crawler_spawn_egg", ModEntities.MAGMA_CRAWLER);
        registerSpawnEgg("soul_reaper_spawn_egg", ModEntities.SOUL_REAPER);
        registerSpawnEgg("aether_valkyrie_spawn_egg", ModEntities.AETHER_VALKYRIE);
        registerSpawnEgg("void_wraith_spawn_egg", ModEntities.VOID_WRAITH);
        registerSpawnEgg("crystal_golem_spawn_egg", ModEntities.CRYSTAL_GOLEM);
        registerSpawnEgg("goblin_scout_spawn_egg", ModEntities.GOBLIN_SCOUT);
        registerSpawnEgg("shadow_skeleton_spawn_egg", ModEntities.SHADOW_SKELETON);
        registerSpawnEgg("npc_elder_spawn_egg", ModEntities.NPC_ELDER);
        registerSpawnEgg("npc_merchant_spawn_egg", ModEntities.NPC_MERCHANT);
        registerSpawnEgg("npc_trainer_spawn_egg", ModEntities.NPC_TRAINER);

        // 8) Native Sophisticated Backpacks (5 tiered backpacks + 3 upgrade modules = 8 items)
        BackpackItems.register();
    }

    private static ArmorMaterial buildClassArmorMaterial(String slug, int tier) {
        String setId = slug + "_" + tier;
        int durability = switch (tier) {
            case 1 -> 18;
            case 2 -> 32;
            default -> 40;
        };
        TagKey<Item> repair = switch (tier) {
            case 1 -> ItemTags.REPAIRS_IRON_ARMOR;
            case 2 -> ItemTags.REPAIRS_DIAMOND_ARMOR;
            default -> ItemTags.REPAIRS_NETHERITE_ARMOR;
        };
        float toughness = switch (tier) {
            case 1 -> 0.5f;
            case 2 -> 2.0f;
            default -> 3.0f;
        };
        int enchant = switch (tier) {
            case 1 -> 12;
            case 2 -> 16;
            default -> 20;
        };

        // Ajuste de perfil por classe (tanques pesados, conjuradores leves, ágeis médios)
        boolean heavy = "guerreiro".equals(slug) || "paladino".equals(slug);
        boolean light = "mago".equals(slug) || "bruxo".equals(slug) || "bardo".equals(slug);

        int head = (tier == 1 ? 2 : 3) + (heavy && tier == 3 ? 1 : 0) - (light && tier == 1 ? 1 : 0);
        int chest = (tier == 1 ? 6 : (tier == 2 ? 7 : 8)) + (heavy ? 1 : 0) - (light ? 2 : 0);
        int legs = (tier == 1 ? 5 : (tier == 2 ? 6 : 6)) + (heavy && tier >= 2 ? 1 : 0) - (light ? 1 : 0);
        int boots = (tier == 1 ? 2 : 3) - (light && tier == 1 ? 1 : 0);

        float kbRes = 0.0f;
        if ("guerreiro".equals(slug)) {
            kbRes = 0.05f * tier;
        } else if ("paladino".equals(slug)) {
            kbRes = 0.04f * tier;
        }
        if (light) {
            enchant += 5;
            toughness = Math.max(0.0f, toughness - 0.5f);
        }

        RegistryEntry<SoundEvent> equipSound;
        if (light) {
            equipSound = (tier == 3) ? SoundEvents.ITEM_ARMOR_EQUIP_GOLD : SoundEvents.ITEM_ARMOR_EQUIP_LEATHER;
        } else if (heavy) {
            equipSound = switch (tier) {
                case 1 -> SoundEvents.ITEM_ARMOR_EQUIP_IRON;
                case 2 -> SoundEvents.ITEM_ARMOR_EQUIP_DIAMOND;
                default -> SoundEvents.ITEM_ARMOR_EQUIP_NETHERITE;
            };
        } else {
            equipSound = switch (tier) {
                case 1 -> SoundEvents.ITEM_ARMOR_EQUIP_CHAIN;
                case 2 -> SoundEvents.ITEM_ARMOR_EQUIP_DIAMOND;
                default -> SoundEvents.ITEM_ARMOR_EQUIP_NETHERITE;
            };
        }

        return CustomArmorItem.buildMaterial(
                setId, durability, head, chest, legs, boots,
                enchant, equipSound, toughness, kbRes, repair
        );
    }

    private static CustomArmorItem.ArmorSetInfo buildClassArmorInfo(String slug, int tier) {
        String setId = slug + "_" + tier;
        return switch (slug) {
            case "guerreiro" -> new CustomArmorItem.ArmorSetInfo(
                    setId, slug, "Armadura do Guerreiro", tier, 4,
                    (tier >= 2 ? "Força II" : "Força I") + " + " + (tier == 3 ? "Resistência II" : "Resistência I") + " + Anti-Repulsão",
                    "Lentidão I (armadura pesada)",
                    "Tanque de linha de frente com dano e defesa ampliados"
            );
            case "bruxo" -> new CustomArmorItem.ArmorSetInfo(
                    setId, slug, "Traje do Bruxo", tier, 4,
                    "+" + (tier == 1 ? 3 : (tier == 2 ? 5 : 8)) + " MP/s + Dano Sombrio (+" + (tier * 2) + ") + Visão Noturna",
                    "Fraqueza física corpo-a-corpo" + (tier == 1 ? " + Fome leve" : ""),
                    "Potencializa cajados sombrios e decomposição arcana"
            );
            case "mago" -> new CustomArmorItem.ArmorSetInfo(
                    setId, slug, "Vestes do Mago", tier, 4,
                    "+" + (tier * 40) + " Mana Máx + Regen +" + (tier == 1 ? 4 : (tier == 2 ? 6 : 9)) + " MP/s" + (tier == 3 ? " + Queda Lenta" : ""),
                    "Defesa física menor (+15% dano corpo-a-corpo recebido)",
                    "Reserva arcana massiva para conjuração contínua"
            );
            case "paladino" -> new CustomArmorItem.ArmorSetInfo(
                    setId, slug, "Armadura do Paladino", tier, 4,
                    (tier >= 2 ? "Regeneração II + Resistência ao Fogo" : "Regeneração I") + " + Aura de Cura",
                    "Lentidão I (placas sagradas pesadas)",
                    "Cura aliados próximos a cada 3s e resiste ao fogo"
            );
            case "vampiro" -> new CustomArmorItem.ArmorSetInfo(
                    setId, slug, "Traje do Vampiro", tier, 4,
                    "Roubo de Vida (" + (tier == 1 ? "15%" : (tier == 2 ? "22%" : "30%")) + ") + " + (tier >= 2 ? "Velocidade II" : "Velocidade I") + " + Visão Noturna",
                    "Sensibilidade Solar (Fraqueza e queimadura sob sol direto)",
                    "Predador noturno sustenta vida a cada golpe"
            );
            case "bardo" -> new CustomArmorItem.ArmorSetInfo(
                    setId, slug, "Traje do Bardo", tier, 4,
                    (tier >= 2 ? "Velocidade II + Pressa II" : "Velocidade I + Pressa I") + " + Sorte + Regen Mana (+" + (tier == 1 ? 2 : (tier == 2 ? 3 : 5)) + " MP/s)",
                    "Menos armadura bruta (+10% dano corpo-a-corpo)",
                    "Ritmo ágil para suporte musical e exploração"
            );
            case "arqueiro" -> new CustomArmorItem.ArmorSetInfo(
                    setId, slug, "Traje do Arqueiro", tier, 4,
                    (tier >= 2 ? "Velocidade II" : "Velocidade I") + " + " + (tier == 3 ? "Salto II" : "Salto I") + " + Dano à distância (+" + (tier * 2) + ")",
                    "+12% dano recebido em combate corpo-a-corpo",
                    "Mobilidade superior e flechas letais de longa distância"
            );
            default -> new CustomArmorItem.ArmorSetInfo(
                    setId, "assassino", "Traje do Assassino", tier, 4,
                    "Velocidade II + " + (tier == 3 ? "Salto II" : "Salto I") + " + Invisibilidade ao agachar parado",
                    (tier <= 2 ? "Fome ligeiramente mais rápida" : "Nenhuma penalidade de fome no Tier III"),
                    "Furtividade letal e reposicionamento instantâneo"
            );
        };
    }

    static Item registerExternal(String name, Function<Item.Settings, Item> factory) {
        return registerSimple(name, factory);
    }

    private static Item registerSimple(String name, Function<Item.Settings, Item> factory) {
        RegistryKey<Item> key = RegistryKey.of(RegistryKeys.ITEM, AetheriaMod.id(name));
        Item.Settings settings = new Item.Settings().registryKey(key);
        return registerItem(name, key, factory.apply(settings));
    }

    private static Item registerSword(String name, ToolMaterial material, float dmgBonus, float speed, boolean fireproof) {
        RegistryKey<Item> key = RegistryKey.of(RegistryKeys.ITEM, AetheriaMod.id(name));
        Item.Settings settings = new Item.Settings().registryKey(key);
        if (fireproof) {
            settings.fireproof();
        }
        return registerItem(name, key, new ReforgeableSwordItem(material, dmgBonus, speed, settings));
    }

    private static Item registerAxe(String name, ToolMaterial material, float attackDamage, float attackSpeed, boolean fireproof) {
        RegistryKey<Item> key = RegistryKey.of(RegistryKeys.ITEM, AetheriaMod.id(name));
        Item.Settings settings = new Item.Settings().registryKey(key);
        if (fireproof) {
            settings.fireproof();
        }
        return registerItem(name, key, new ReforgeableAxeItem(material, attackDamage, attackSpeed, settings));
    }

    private static Item registerCustomArmor(
            String name,
            ArmorMaterial material,
            EquipmentType type,
            boolean fireproof,
            CustomArmorItem.ArmorSetInfo info
    ) {
        RegistryKey<Item> key = RegistryKey.of(RegistryKeys.ITEM, AetheriaMod.id(name));
        Item.Settings settings = new Item.Settings().registryKey(key);
        if (fireproof) {
            settings.fireproof();
        }
        return registerItem(name, key, new CustomArmorItem(material, type, settings, info));
    }

    private static Item registerSpawnEgg(String name, EntityType<? extends MobEntity> entityType) {
        RegistryKey<Item> key = RegistryKey.of(RegistryKeys.ITEM, AetheriaMod.id(name));
        Item.Settings settings = new Item.Settings().registryKey(key);
        return registerItem(name, key, new SpawnEggItem(entityType, settings));
    }

    private static Item registerItem(String name, RegistryKey<Item> key, Item item) {
        Item registered = Registry.register(Registries.ITEM, key, item);
        ITEMS.put(name, registered);
        return registered;
    }

    // =========================================================================
    // Interactive Relics & Custom Item Implementations
    // =========================================================================

    private static final class ClassScrollItem extends Item {
        ClassScrollItem(Settings settings) {
            super(settings);
        }

        @Override
        public ActionResult use(World world, PlayerEntity user, Hand hand) {
            if (!world.isClient && user instanceof ServerPlayerEntity player) {
                if (!player.isSneaking()) {
                    player.sendMessage(Text.literal("§eSegure §7Agachar + Usar§e para trocar de classe (ou pressione §e[K]§e no Menu RPG)."), true);
                    return ActionResult.SUCCESS;
                }
                RpgStateManager state = RpgStateManager.get(player.getServer());
                PlayerRpgData data = state.getOrCreatePlayer(player.getUuid());
                RpgClass current = RpgClass.fromSlug(data.classSlug);
                RpgClass next = (current == null) ? RpgClass.GUERREIRO : current.next();
                RpgEvents.handleSelectClass(player, next.slug);
                player.sendMessage(Text.literal("§7Dica: pressione §e[K]§7 para abrir o Menu RPG ou use §e/aetheria class <classe>§7."), false);
            }
            return ActionResult.SUCCESS;
        }
    }

    private static final class AbilityAmuletItem extends Item {
        AbilityAmuletItem(Settings settings) {
            super(settings);
        }

        @Override
        public ActionResult use(World world, PlayerEntity user, Hand hand) {
            if (!world.isClient && user instanceof ServerPlayerEntity player) {
                int slot = player.isSneaking() ? 2 : 1;
                RpgEvents.handleCastSkill(player, slot);
            }
            return ActionResult.SUCCESS;
        }
    }

    private static final class QuickCastItem extends Item {
        private final int slot;

        QuickCastItem(Settings settings, int slot) {
            super(settings);
            this.slot = slot;
        }

        @Override
        public ActionResult use(World world, PlayerEntity user, Hand hand) {
            if (!world.isClient && user instanceof ServerPlayerEntity player) {
                RpgEvents.handleCastSkillFromItem(player, this.slot);
            }
            return ActionResult.SUCCESS;
        }
    }

    private static final class DimensionalCompassItem extends Item {
        DimensionalCompassItem(Settings settings) {
            super(settings);
        }

        @Override
        public ActionResult use(World world, PlayerEntity user, Hand hand) {
            if (!world.isClient && user instanceof ServerPlayerEntity player) {
                DimensionArchitect.cycleRealm(player);
            }
            return ActionResult.SUCCESS;
        }
    }

    private static final class ReforgeableSwordItem extends SwordItem {
        ReforgeableSwordItem(ToolMaterial material, float attackDamage, float attackSpeed, Settings settings) {
            super(material, attackDamage, attackSpeed, settings);
        }

        @Override
        public boolean hasGlint(ItemStack stack) {
            return super.hasGlint(stack) || ReforgeSystem.getLevel(stack) >= 4;
        }

        @Override
        public void appendTooltip(ItemStack stack, TooltipContext context, List<Text> tooltip, TooltipType type) {
            super.appendTooltip(stack, context, tooltip, type);
            ReforgeSystem.appendUpgradeTooltip(stack, tooltip);
        }
    }

    private static final class ReforgeableAxeItem extends AxeItem {
        ReforgeableAxeItem(ToolMaterial material, float attackDamage, float attackSpeed, Settings settings) {
            super(material, attackDamage, attackSpeed, settings);
        }

        @Override
        public boolean hasGlint(ItemStack stack) {
            return super.hasGlint(stack) || ReforgeSystem.getLevel(stack) >= 4;
        }

        @Override
        public void appendTooltip(ItemStack stack, TooltipContext context, List<Text> tooltip, TooltipType type) {
            super.appendTooltip(stack, context, tooltip, type);
            ReforgeSystem.appendUpgradeTooltip(stack, tooltip);
        }
    }

    private static final class RunicHammerItem extends Item {
        RunicHammerItem(Settings settings) {
            super(settings);
        }

        @Override
        public ActionResult use(World world, PlayerEntity user, Hand hand) {
            if (!world.isClient && user instanceof ServerPlayerEntity player) {
                return ReforgeSystem.useRunicHammer(player, hand);
            }
            return ActionResult.SUCCESS;
        }

        @Override
        public void appendTooltip(ItemStack stack, TooltipContext context, List<Text> tooltip, TooltipType type) {
            super.appendTooltip(stack, context, tooltip, type);
            ReforgeSystem.appendHammerTooltip(tooltip);
        }
    }

    private static final class RiftCrystalItem extends Item {
        RiftCrystalItem(Settings settings) {
            super(settings);
        }

        @Override
        public ActionResult use(World world, PlayerEntity user, Hand hand) {
            if (!world.isClient && user instanceof ServerPlayerEntity player) {
                RpgEvents.toggleRift(player);
            }
            return ActionResult.SUCCESS;
        }
    }

    private static final class GuideItem extends Item {
        GuideItem(Settings settings) {
            super(settings);
        }

        @Override
        public ActionResult use(World world, PlayerEntity user, Hand hand) {
            if (!world.isClient && user instanceof ServerPlayerEntity player) {
                player.sendMessage(Text.literal("§6§l=== 📖 GUIA AETHERIA RPG v4.3 (FABRIC 1.21.4) ==="), false);
                player.sendMessage(Text.literal("§e• [K] Menu RPG§7 · §e[J] Árvore de Talentos (24 nós)§7 · §e[R]/[G]/[V] Magias & Ultimates§7 · §e[H] HUD"), false);
                player.sendMessage(Text.literal("§b• 8 Classes: §fguerreiro, bruxo, mago, paladino, vampiro, bardo, arqueiro, assassino"), false);
                player.sendMessage(Text.literal("§c• 4 Reinos: §aOverworld §7→ §cUmbra Pyra (Nether) §7→ §bÉter Celeste §7→ §5Abismo Estelar"), false);
                player.sendMessage(Text.literal("§6• Forja Rúnica: §fUse o §eMartelo Rúnico §fem armas/armaduras até §d+5 MÍTICO §7(Agachar+Usar = requisitos)."), false);
                player.sendMessage(Text.literal("§d• Fenda Arcana: §fUse o §dCristal da Fenda §fpara enfrentar 5 ondas épicas."), false);
                player.sendMessage(Text.literal("§7Comandos: §e/aetheria help | class | skill | bind | tree | respec | realm | stats | boss"), false);
            }
            return ActionResult.SUCCESS;
        }
    }

    private static final class MapItem extends Item {
        MapItem(Settings settings) {
            super(settings);
        }

        @Override
        public ActionResult use(World world, PlayerEntity user, Hand hand) {
            if (!world.isClient && user instanceof ServerPlayerEntity player) {
                ServerWorld sw = player.getServerWorld();
                String realm = DimensionArchitect.getRealmName(sw);
                BlockPos pos = player.getBlockPos();
                player.sendMessage(Text.literal("§6🗺 Mapa de Aetheria §7— Reino atual: §b" + realm + " §7(" + pos.getX() + ", " + pos.getY() + ", " + pos.getZ() + ")"), false);
                player.sendMessage(Text.literal("§7• Santuários: §cUmbra Pyra (64, ~66, 64) §7| §bÉter Celeste (0, 72, 0) §7| §5Abismo Estelar (0, 68, 0)"), false);
            }
            return ActionResult.SUCCESS;
        }
    }

    private static final class AnimatorOrbItem extends Item {
        AnimatorOrbItem(Settings settings) {
            super(settings);
        }

        @Override
        public ActionResult use(World world, PlayerEntity user, Hand hand) {
            if (!world.isClient && user instanceof ServerPlayerEntity player) {
                RpgStateManager state = RpgStateManager.get(player.getServer());
                PlayerRpgData data = state.getOrCreatePlayer(player.getUuid());
                data.auraMode = (data.auraMode + 1) % 4;
                state.markDirty();
                String label = switch (data.auraMode) {
                    case 1 -> "§bAura Arcana (End Rod)";
                    case 2 -> "§cAura de Umbra Pyra (Chama Azul)";
                    case 3 -> "§dAura do Eclipse (Encantamento)";
                    default -> "§7Desativada";
                };
                ServerWorld sw = player.getServerWorld();
                sw.spawnParticles(ParticleTypes.END_ROD, player.getX(), player.getY() + 1.0, player.getZ(), 16, 0.6, 0.6, 0.6, 0.05);
                sw.playSound(null, player.getBlockPos(), SoundEvents.BLOCK_ENCHANTMENT_TABLE_USE, SoundCategory.PLAYERS, 0.9f, 1.2f);
                player.sendMessage(Text.literal("§d✦ Orbe Animador: " + label), true);
            }
            return ActionResult.SUCCESS;
        }
    }

    private static final class PerformanceCharmItem extends Item {
        PerformanceCharmItem(Settings settings) {
            super(settings);
        }

        @Override
        public ActionResult use(World world, PlayerEntity user, Hand hand) {
            if (!world.isClient && user instanceof ServerPlayerEntity player) {
                RpgStateManager state = RpgStateManager.get(player.getServer());
                PlayerRpgData data = state.getOrCreatePlayer(player.getUuid());
                player.sendMessage(Text.literal("§a✦ Amuleto de Desempenho: §fServidor estável · Nv.§e" + data.level + " §7· Fendas vencidas: §d" + data.riftClears), true);
            }
            return ActionResult.SUCCESS;
        }
    }

    private static final class BossSummonItem extends Item {
        private final EntityType<? extends MobEntity> bossType;
        private final String displayName;

        BossSummonItem(Settings settings, EntityType<? extends MobEntity> bossType, String displayName) {
            super(settings);
            this.bossType = bossType;
            this.displayName = displayName;
        }

        @Override
        public ActionResult use(World world, PlayerEntity user, Hand hand) {
            if (!world.isClient && user instanceof ServerPlayerEntity player) {
                ServerWorld sw = player.getServerWorld();
                BlockPos spawnPos = player.getBlockPos().add((int) (player.getRotationVector().x * 6), 1, (int) (player.getRotationVector().z * 6));
                MobEntity boss = this.bossType.spawn(sw, spawnPos, SpawnReason.MOB_SUMMONED);
                if (boss != null) {
                    sw.playSound(null, spawnPos, SoundEvents.ENTITY_WITHER_SPAWN, SoundCategory.HOSTILE, 1.0f, 0.9f);
                    sw.spawnParticles(ParticleTypes.SOUL_FIRE_FLAME, spawnPos.getX() + 0.5, spawnPos.getY() + 1.5, spawnPos.getZ() + 0.5, 32, 1.0, 1.2, 1.0, 0.08);
                    player.sendMessage(Text.literal("§c⚠ " + this.displayName + " §cdespertou!"), false);
                    if (!player.isCreative()) {
                        player.getStackInHand(hand).decrement(1);
                    }
                }
            }
            return ActionResult.SUCCESS;
        }
    }

    private static final class CompanionCharmItem extends Item {
        CompanionCharmItem(Settings settings) {
            super(settings);
        }

        @Override
        public ActionResult use(World world, PlayerEntity user, Hand hand) {
            if (!world.isClient && user instanceof ServerPlayerEntity player) {
                ServerWorld sw = player.getServerWorld();
                WolfEntity wolf = EntityType.WOLF.spawn(sw, player.getBlockPos().add(1, 0, 1), SpawnReason.MOB_SUMMONED);
                if (wolf != null) {
                    wolf.setOwner(player);
                    wolf.setCustomName(Text.literal("§e🐺 Guardião de Aetheria"));
                    wolf.setCustomNameVisible(true);
                    sw.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_WOLF_AMBIENT, SoundCategory.NEUTRAL, 1.0f, 1.0f);
                    player.sendMessage(Text.literal("§a🐺 Seu Guardião Lobo chegou para protegê-lo!"), true);
                    player.getItemCooldownManager().set(player.getStackInHand(hand), 400);
                }
            }
            return ActionResult.SUCCESS;
        }
    }

    private static final class RuneBuffItem extends Item {
        private final RegistryEntry<StatusEffect> effect;
        private final int duration;
        private final int amplifier;
        private final String label;

        RuneBuffItem(Settings settings, RegistryEntry<StatusEffect> effect, int duration, int amplifier, String label) {
            super(settings);
            this.effect = effect;
            this.duration = duration;
            this.amplifier = amplifier;
            this.label = label;
        }

        @Override
        public ActionResult use(World world, PlayerEntity user, Hand hand) {
            if (!world.isClient && user instanceof ServerPlayerEntity player) {
                player.addStatusEffect(new StatusEffectInstance(this.effect, this.duration, this.amplifier));
                ServerWorld sw = player.getServerWorld();
                sw.spawnParticles(ParticleTypes.END_ROD, player.getX(), player.getY() + 1.0, player.getZ(), 14, 0.5, 0.6, 0.5, 0.05);
                sw.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_EXPERIENCE_ORB_PICKUP, SoundCategory.PLAYERS, 1.0f, 1.2f);
                player.sendMessage(Text.literal("§b🔮 Runa de " + this.label + " ativada!"), true);
                if (!player.isCreative()) {
                    player.getStackInHand(hand).decrement(1);
                }
            }
            return ActionResult.SUCCESS;
        }
    }
}
