package com.aetheria.world;

import com.aetheria.AetheriaMod;
import com.aetheria.entity.ModEntities;
import net.fabricmc.fabric.api.biome.v1.BiomeModifications;
import net.fabricmc.fabric.api.biome.v1.BiomeSelectors;
import net.minecraft.entity.SpawnGroup;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.world.gen.GenerationStep;
import net.minecraft.world.gen.feature.PlacedFeature;

public final class ModWorldGen {

    // Overworld ores
    public static final RegistryKey<PlacedFeature> AMBAR_ORE = placed("ambar_ore");
    public static final RegistryKey<PlacedFeature> ACO_ORE = placed("aco_ore");
    public static final RegistryKey<PlacedFeature> MITHRIL_ORE = placed("mithril_ore");
    public static final RegistryKey<PlacedFeature> ADAMANTITA_ORE = placed("adamantita_ore");

    // Umbra Pyra Nether remake features
    public static final RegistryKey<PlacedFeature> PYRA_OBSIDIAN_PATCH = placed("pyra_obsidian_patch");
    public static final RegistryKey<PlacedFeature> ASH_CRUST_PATCH = placed("ash_crust_patch");
    public static final RegistryKey<PlacedFeature> SOUL_MAGMA_CRYSTAL_VEIN = placed("soul_magma_crystal_vein");
    public static final RegistryKey<PlacedFeature> IGNIS_ORE_CLUSTER = placed("ignis_ore_cluster");

    private ModWorldGen() {
    }

    private static RegistryKey<PlacedFeature> placed(String name) {
        return RegistryKey.of(RegistryKeys.PLACED_FEATURE, AetheriaMod.id(name));
    }

    public static void register() {
        // 4 Overworld Ores
        BiomeModifications.addFeature(BiomeSelectors.foundInOverworld(), GenerationStep.Feature.UNDERGROUND_ORES, AMBAR_ORE);
        BiomeModifications.addFeature(BiomeSelectors.foundInOverworld(), GenerationStep.Feature.UNDERGROUND_ORES, ACO_ORE);
        BiomeModifications.addFeature(BiomeSelectors.foundInOverworld(), GenerationStep.Feature.UNDERGROUND_ORES, MITHRIL_ORE);
        BiomeModifications.addFeature(BiomeSelectors.foundInOverworld(), GenerationStep.Feature.UNDERGROUND_ORES, ADAMANTITA_ORE);

        // 4 Umbra Pyra Nether Features
        BiomeModifications.addFeature(BiomeSelectors.foundInTheNether(), GenerationStep.Feature.UNDERGROUND_ORES, PYRA_OBSIDIAN_PATCH);
        BiomeModifications.addFeature(BiomeSelectors.foundInTheNether(), GenerationStep.Feature.UNDERGROUND_ORES, ASH_CRUST_PATCH);
        BiomeModifications.addFeature(BiomeSelectors.foundInTheNether(), GenerationStep.Feature.UNDERGROUND_ORES, SOUL_MAGMA_CRYSTAL_VEIN);
        BiomeModifications.addFeature(BiomeSelectors.foundInTheNether(), GenerationStep.Feature.UNDERGROUND_ORES, IGNIS_ORE_CLUSTER);

        // Native Umbra Pyra Nether Spawns
        BiomeModifications.addSpawn(BiomeSelectors.foundInTheNether(), SpawnGroup.MONSTER, ModEntities.CINDER_DEMON, 35, 1, 2);
        BiomeModifications.addSpawn(BiomeSelectors.foundInTheNether(), SpawnGroup.MONSTER, ModEntities.MAGMA_CRAWLER, 40, 1, 3);
        BiomeModifications.addSpawn(BiomeSelectors.foundInTheNether(), SpawnGroup.MONSTER, ModEntities.SOUL_REAPER, 25, 1, 2);
    }
}
