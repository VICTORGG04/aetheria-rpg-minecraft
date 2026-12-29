package com.aetheria.registry;

import com.aetheria.AetheriaMod;
import com.aetheria.world.DimensionArchitect;
import net.minecraft.block.AbstractBlock;
import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.sound.BlockSoundGroup;
import net.minecraft.util.ActionResult;
import net.minecraft.util.hit.BlockHitResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;

import java.util.LinkedHashMap;
import java.util.Map;

public final class ModBlocks {

    public static final Map<String, Block> BLOCKS = new LinkedHashMap<>();

    public static Block ACO_ORE;
    public static Block ADAMANTITA_ORE;
    public static Block AETHER_CRYSTAL_BLOCK;
    public static Block AETHER_ORE;
    public static Block AETHER_STONE;
    public static Block AMBAR_ORE;
    public static Block ASH_CRUST;
    public static Block IGNIS_ORE;
    public static Block MITHRIL_BLOCK;
    public static Block MITHRIL_ORE;
    public static Block PORTAL_CORE_BLOCK;
    public static Block PYRA_OBSIDIAN;
    public static Block RUNESTONE_BLOCK;
    public static Block SOUL_MAGMA_CRYSTAL;

    private ModBlocks() {
    }

    public static Block get(String name) {
        return BLOCKS.get(name);
    }

    public static void register() {
        ACO_ORE = registerStandard("aco_ore", 3.5f, 4.0f, 0, BlockSoundGroup.STONE);
        ADAMANTITA_ORE = registerStandard("adamantita_ore", 6.0f, 9.0f, 0, BlockSoundGroup.DEEPSLATE);
        AETHER_CRYSTAL_BLOCK = registerStandard("aether_crystal_block", 3.0f, 6.0f, 12, BlockSoundGroup.AMETHYST_BLOCK);
        AETHER_ORE = registerStandard("aether_ore", 4.5f, 6.0f, 7, BlockSoundGroup.STONE);
        AETHER_STONE = registerStandard("aether_stone", 2.5f, 5.0f, 0, BlockSoundGroup.STONE);
        AMBAR_ORE = registerStandard("ambar_ore", 3.0f, 3.5f, 0, BlockSoundGroup.STONE);
        ASH_CRUST = registerStandard("ash_crust", 2.0f, 3.0f, 0, BlockSoundGroup.BASALT);
        IGNIS_ORE = registerStandard("ignis_ore", 5.0f, 7.0f, 9, BlockSoundGroup.NETHER_ORE);
        MITHRIL_BLOCK = registerStandard("mithril_block", 5.5f, 8.0f, 4, BlockSoundGroup.METAL);
        MITHRIL_ORE = registerStandard("mithril_ore", 4.5f, 6.0f, 0, BlockSoundGroup.DEEPSLATE);
        PORTAL_CORE_BLOCK = registerBlock("portal_core_block",
                new PortalCoreBlock(createSettings("portal_core_block", 8.0f, 1200.0f, 15, BlockSoundGroup.AMETHYST_BLOCK)));
        PYRA_OBSIDIAN = registerStandard("pyra_obsidian", 12.0f, 600.0f, 0, BlockSoundGroup.BASALT);
        RUNESTONE_BLOCK = registerStandard("runestone_block", 6.0f, 10.0f, 6, BlockSoundGroup.DEEPSLATE_BRICKS);
        SOUL_MAGMA_CRYSTAL = registerStandard("soul_magma_crystal", 4.0f, 6.0f, 13, BlockSoundGroup.AMETHYST_BLOCK);
    }

    private static AbstractBlock.Settings createSettings(
            String name,
            float hardness,
            float resistance,
            int lightLevel,
            BlockSoundGroup sounds
    ) {
        RegistryKey<Block> key = RegistryKey.of(RegistryKeys.BLOCK, AetheriaMod.id(name));
        AbstractBlock.Settings settings = AbstractBlock.Settings.create()
                .registryKey(key)
                .strength(hardness, resistance)
                .requiresTool()
                .sounds(sounds);
        if (lightLevel > 0) {
            settings.luminance(state -> lightLevel);
        }
        return settings;
    }

    private static Block registerStandard(String name, float hardness, float resistance, int lightLevel, BlockSoundGroup sounds) {
        return registerBlock(name, new Block(createSettings(name, hardness, resistance, lightLevel, sounds)));
    }

    private static Block registerBlock(String name, Block block) {
        RegistryKey<Block> key = RegistryKey.of(RegistryKeys.BLOCK, AetheriaMod.id(name));
        Block registered = Registry.register(Registries.BLOCK, key, block);
        BLOCKS.put(name, registered);
        return registered;
    }

    public static final class PortalCoreBlock extends Block {
        public PortalCoreBlock(Settings settings) {
            super(settings);
        }

        @Override
        protected ActionResult onUse(BlockState state, World world, BlockPos pos, PlayerEntity player, BlockHitResult hit) {
            if (!world.isClient && player instanceof ServerPlayerEntity serverPlayer) {
                DimensionArchitect.cycleRealm(serverPlayer);
            }
            return ActionResult.SUCCESS;
        }
    }
}
