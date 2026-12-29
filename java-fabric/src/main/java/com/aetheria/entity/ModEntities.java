package com.aetheria.entity;

import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.minecraft.entity.Entity;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.SpawnGroup;
import net.minecraft.entity.SpawnLocationTypes;
import net.minecraft.entity.SpawnRestriction;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.util.Identifier;
import net.minecraft.world.Heightmap;

/**
 * Registers all 15 Aetheria RPG v4.0.0 EntityTypes, attributes, and Nether/realm SpawnRestrictions
 * for Minecraft Java Edition 1.21.4 (Yarn 1.21.4+build.8).
 */
public final class ModEntities {
    public static final EntityType<AncientGolemEntity> ANCIENT_GOLEM = registerEntity(
            "ancient_golem",
            EntityType.Builder.create(AncientGolemEntity::new, SpawnGroup.MONSTER)
                    .dimensions(1.3F, 2.2F).maxTrackingRange(10)
    );
    public static final EntityType<IgnisOverlordEntity> IGNIS_OVERLORD = registerEntity(
            "ignis_overlord",
            EntityType.Builder.create(IgnisOverlordEntity::new, SpawnGroup.MONSTER)
                    .dimensions(1.4F, 2.6F).makeFireImmune().maxTrackingRange(10)
    );
    public static final EntityType<ShadowQueenEntity> SHADOW_QUEEN = registerEntity(
            "shadow_queen",
            EntityType.Builder.create(ShadowQueenEntity::new, SpawnGroup.MONSTER)
                    .dimensions(0.9F, 2.3F).maxTrackingRange(10)
    );
    public static final EntityType<EclipseArchonEntity> ECLIPSE_ARCHON = registerEntity(
            "eclipse_archon",
            EntityType.Builder.create(EclipseArchonEntity::new, SpawnGroup.MONSTER)
                    .dimensions(1.0F, 2.5F).maxTrackingRange(10)
    );
    public static final EntityType<CinderDemonEntity> CINDER_DEMON = registerEntity(
            "cinder_demon",
            EntityType.Builder.create(CinderDemonEntity::new, SpawnGroup.MONSTER)
                    .dimensions(0.8F, 2.0F).makeFireImmune().maxTrackingRange(8)
    );
    public static final EntityType<MagmaCrawlerEntity> MAGMA_CRAWLER = registerEntity(
            "magma_crawler",
            EntityType.Builder.create(MagmaCrawlerEntity::new, SpawnGroup.MONSTER)
                    .dimensions(1.25F, 0.85F).makeFireImmune().maxTrackingRange(8)
    );
    public static final EntityType<SoulReaperEntity> SOUL_REAPER = registerEntity(
            "soul_reaper",
            EntityType.Builder.create(SoulReaperEntity::new, SpawnGroup.MONSTER)
                    .dimensions(0.85F, 2.1F).makeFireImmune().maxTrackingRange(8)
    );
    public static final EntityType<AetherValkyrieEntity> AETHER_VALKYRIE = registerEntity(
            "aether_valkyrie",
            EntityType.Builder.create(AetherValkyrieEntity::new, SpawnGroup.MONSTER)
                    .dimensions(0.75F, 2.0F).maxTrackingRange(8)
    );
    public static final EntityType<VoidWraithEntity> VOID_WRAITH = registerEntity(
            "void_wraith",
            EntityType.Builder.create(VoidWraithEntity::new, SpawnGroup.MONSTER)
                    .dimensions(0.75F, 2.05F).maxTrackingRange(8)
    );
    public static final EntityType<CrystalGolemEntity> CRYSTAL_GOLEM = registerEntity(
            "crystal_golem",
            EntityType.Builder.create(CrystalGolemEntity::new, SpawnGroup.MONSTER)
                    .dimensions(1.1F, 1.9F).maxTrackingRange(8)
    );
    public static final EntityType<GoblinScoutEntity> GOBLIN_SCOUT = registerEntity(
            "goblin_scout",
            EntityType.Builder.create(GoblinScoutEntity::new, SpawnGroup.MONSTER)
                    .dimensions(0.6F, 1.5F).maxTrackingRange(8)
    );
    public static final EntityType<ShadowSkeletonEntity> SHADOW_SKELETON = registerEntity(
            "shadow_skeleton",
            EntityType.Builder.create(ShadowSkeletonEntity::new, SpawnGroup.MONSTER)
                    .dimensions(0.7F, 1.9F).maxTrackingRange(8)
    );
    public static final EntityType<AetheriaNpcEntity> NPC_ELDER = registerEntity(
            "npc_elder",
            EntityType.Builder.create(AetheriaNpcEntity::new, SpawnGroup.CREATURE)
                    .dimensions(0.7F, 1.9F).maxTrackingRange(8)
    );
    public static final EntityType<AetheriaNpcEntity> NPC_MERCHANT = registerEntity(
            "npc_merchant",
            EntityType.Builder.create(AetheriaNpcEntity::new, SpawnGroup.CREATURE)
                    .dimensions(0.7F, 1.9F).maxTrackingRange(8)
    );
    public static final EntityType<AetheriaNpcEntity> NPC_TRAINER = registerEntity(
            "npc_trainer",
            EntityType.Builder.create(AetheriaNpcEntity::new, SpawnGroup.CREATURE)
                    .dimensions(0.7F, 1.9F).maxTrackingRange(8)
    );

    private ModEntities() {
    }

    private static <T extends Entity> EntityType<T> registerEntity(String name, EntityType.Builder<T> builder) {
        RegistryKey<EntityType<?>> key = RegistryKey.of(RegistryKeys.ENTITY_TYPE, Identifier.of("aetheria", name));
        return Registry.register(Registries.ENTITY_TYPE, key, builder.build(key));
    }

    public static void register() {
        FabricDefaultAttributeRegistry.register(ANCIENT_GOLEM, AncientGolemEntity.createAttributes());
        FabricDefaultAttributeRegistry.register(IGNIS_OVERLORD, IgnisOverlordEntity.createAttributes());
        FabricDefaultAttributeRegistry.register(SHADOW_QUEEN, ShadowQueenEntity.createAttributes());
        FabricDefaultAttributeRegistry.register(ECLIPSE_ARCHON, EclipseArchonEntity.createAttributes());
        FabricDefaultAttributeRegistry.register(CINDER_DEMON, CinderDemonEntity.createAttributes());
        FabricDefaultAttributeRegistry.register(MAGMA_CRAWLER, MagmaCrawlerEntity.createAttributes());
        FabricDefaultAttributeRegistry.register(SOUL_REAPER, SoulReaperEntity.createAttributes());
        FabricDefaultAttributeRegistry.register(AETHER_VALKYRIE, AetherValkyrieEntity.createAttributes());
        FabricDefaultAttributeRegistry.register(VOID_WRAITH, VoidWraithEntity.createAttributes());
        FabricDefaultAttributeRegistry.register(CRYSTAL_GOLEM, CrystalGolemEntity.createAttributes());
        FabricDefaultAttributeRegistry.register(GOBLIN_SCOUT, GoblinScoutEntity.createAttributes());
        FabricDefaultAttributeRegistry.register(SHADOW_SKELETON, ShadowSkeletonEntity.createAttributes());
        FabricDefaultAttributeRegistry.register(NPC_ELDER, AetheriaNpcEntity.createAttributes());
        FabricDefaultAttributeRegistry.register(NPC_MERCHANT, AetheriaNpcEntity.createAttributes());
        FabricDefaultAttributeRegistry.register(NPC_TRAINER, AetheriaNpcEntity.createAttributes());

        // Natural spawn restrictions for Umbra Pyra (Nether) & custom realm mobs
        SpawnRestriction.register(
                CINDER_DEMON,
                SpawnLocationTypes.ON_GROUND,
                Heightmap.Type.MOTION_BLOCKING_NO_LEAVES,
                HostileEntity::canSpawnIgnoreLightLevel
        );
        SpawnRestriction.register(
                MAGMA_CRAWLER,
                SpawnLocationTypes.ON_GROUND,
                Heightmap.Type.MOTION_BLOCKING_NO_LEAVES,
                HostileEntity::canSpawnIgnoreLightLevel
        );
        SpawnRestriction.register(
                SOUL_REAPER,
                SpawnLocationTypes.ON_GROUND,
                Heightmap.Type.MOTION_BLOCKING_NO_LEAVES,
                HostileEntity::canSpawnIgnoreLightLevel
        );
        SpawnRestriction.register(
                AETHER_VALKYRIE,
                SpawnLocationTypes.ON_GROUND,
                Heightmap.Type.MOTION_BLOCKING_NO_LEAVES,
                HostileEntity::canSpawnIgnoreLightLevel
        );
        SpawnRestriction.register(
                VOID_WRAITH,
                SpawnLocationTypes.ON_GROUND,
                Heightmap.Type.MOTION_BLOCKING_NO_LEAVES,
                HostileEntity::canSpawnIgnoreLightLevel
        );
    }
}
