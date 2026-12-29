package com.aetheria.client.render;

import com.aetheria.client.render.model.AncientGolemModel;
import com.aetheria.client.render.model.IgnisOverlordModel;
import com.aetheria.client.render.model.ShadowQueenModel;
import com.aetheria.client.render.model.EclipseArchonModel;
import com.aetheria.client.render.model.CinderDemonModel;
import com.aetheria.client.render.model.MagmaCrawlerModel;
import com.aetheria.client.render.model.SoulReaperModel;
import com.aetheria.client.render.model.AetherValkyrieModel;
import com.aetheria.client.render.model.VoidWraithModel;
import com.aetheria.client.render.model.CrystalGolemModel;
import com.aetheria.client.render.model.GoblinScoutModel;
import com.aetheria.client.render.model.ShadowSkeletonModel;
import com.aetheria.client.render.model.NpcElderModel;
import com.aetheria.client.render.model.NpcMerchantModel;
import com.aetheria.client.render.model.NpcTrainerModel;
import com.aetheria.entity.ModEntities;
import net.fabricmc.fabric.api.client.rendering.v1.EntityModelLayerRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.EntityRendererRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.LivingEntityFeatureRendererRegistrationCallback;
import net.minecraft.client.render.entity.PlayerEntityRenderer;
import net.minecraft.client.render.entity.model.EntityModelLayer;
import net.minecraft.util.Identifier;

/**
 * Registers all 15 native Minecraft 1.21.4 EntityModelLayers and MobEntityRenderers for Aetheria RPG.
 */
public final class ModEntityRenderers {
    public static final EntityModelLayer ANCIENT_GOLEM_LAYER = new EntityModelLayer(Identifier.of("aetheria", "ancient_golem"), "main");
    public static final EntityModelLayer IGNIS_OVERLORD_LAYER = new EntityModelLayer(Identifier.of("aetheria", "ignis_overlord"), "main");
    public static final EntityModelLayer SHADOW_QUEEN_LAYER = new EntityModelLayer(Identifier.of("aetheria", "shadow_queen"), "main");
    public static final EntityModelLayer ECLIPSE_ARCHON_LAYER = new EntityModelLayer(Identifier.of("aetheria", "eclipse_archon"), "main");
    public static final EntityModelLayer CINDER_DEMON_LAYER = new EntityModelLayer(Identifier.of("aetheria", "cinder_demon"), "main");
    public static final EntityModelLayer MAGMA_CRAWLER_LAYER = new EntityModelLayer(Identifier.of("aetheria", "magma_crawler"), "main");
    public static final EntityModelLayer SOUL_REAPER_LAYER = new EntityModelLayer(Identifier.of("aetheria", "soul_reaper"), "main");
    public static final EntityModelLayer AETHER_VALKYRIE_LAYER = new EntityModelLayer(Identifier.of("aetheria", "aether_valkyrie"), "main");
    public static final EntityModelLayer VOID_WRAITH_LAYER = new EntityModelLayer(Identifier.of("aetheria", "void_wraith"), "main");
    public static final EntityModelLayer CRYSTAL_GOLEM_LAYER = new EntityModelLayer(Identifier.of("aetheria", "crystal_golem"), "main");
    public static final EntityModelLayer GOBLIN_SCOUT_LAYER = new EntityModelLayer(Identifier.of("aetheria", "goblin_scout"), "main");
    public static final EntityModelLayer SHADOW_SKELETON_LAYER = new EntityModelLayer(Identifier.of("aetheria", "shadow_skeleton"), "main");
    public static final EntityModelLayer NPC_ELDER_LAYER = new EntityModelLayer(Identifier.of("aetheria", "npc_elder"), "main");
    public static final EntityModelLayer NPC_MERCHANT_LAYER = new EntityModelLayer(Identifier.of("aetheria", "npc_merchant"), "main");
    public static final EntityModelLayer NPC_TRAINER_LAYER = new EntityModelLayer(Identifier.of("aetheria", "npc_trainer"), "main");
    public static final EntityModelLayer BACKPACK_LAYER = new EntityModelLayer(Identifier.of("aetheria", "backpack"), "main");

    private ModEntityRenderers() {
    }

    public static void registerClient() {
        EntityModelLayerRegistry.registerModelLayer(ANCIENT_GOLEM_LAYER, AncientGolemModel::getTexturedModelData);
        EntityRendererRegistry.register(ModEntities.ANCIENT_GOLEM, ctx -> new AetheriaMobRenderer<>(ctx, new AncientGolemModel(ctx.getPart(ANCIENT_GOLEM_LAYER)), 1.05F, Identifier.of("aetheria", "textures/entity/ancient_golem.png")));
        EntityModelLayerRegistry.registerModelLayer(IGNIS_OVERLORD_LAYER, IgnisOverlordModel::getTexturedModelData);
        EntityRendererRegistry.register(ModEntities.IGNIS_OVERLORD, ctx -> new AetheriaMobRenderer<>(ctx, new IgnisOverlordModel(ctx.getPart(IGNIS_OVERLORD_LAYER)), 1.15F, Identifier.of("aetheria", "textures/entity/ignis_overlord.png")));
        EntityModelLayerRegistry.registerModelLayer(SHADOW_QUEEN_LAYER, ShadowQueenModel::getTexturedModelData);
        EntityRendererRegistry.register(ModEntities.SHADOW_QUEEN, ctx -> new AetheriaMobRenderer<>(ctx, new ShadowQueenModel(ctx.getPart(SHADOW_QUEEN_LAYER)), 0.85F, Identifier.of("aetheria", "textures/entity/shadow_queen.png")));
        EntityModelLayerRegistry.registerModelLayer(ECLIPSE_ARCHON_LAYER, EclipseArchonModel::getTexturedModelData);
        EntityRendererRegistry.register(ModEntities.ECLIPSE_ARCHON, ctx -> new AetheriaMobRenderer<>(ctx, new EclipseArchonModel(ctx.getPart(ECLIPSE_ARCHON_LAYER)), 0.95F, Identifier.of("aetheria", "textures/entity/eclipse_archon.png")));
        EntityModelLayerRegistry.registerModelLayer(CINDER_DEMON_LAYER, CinderDemonModel::getTexturedModelData);
        EntityRendererRegistry.register(ModEntities.CINDER_DEMON, ctx -> new AetheriaMobRenderer<>(ctx, new CinderDemonModel(ctx.getPart(CINDER_DEMON_LAYER)), 0.55F, Identifier.of("aetheria", "textures/entity/cinder_demon.png")));
        EntityModelLayerRegistry.registerModelLayer(MAGMA_CRAWLER_LAYER, MagmaCrawlerModel::getTexturedModelData);
        EntityRendererRegistry.register(ModEntities.MAGMA_CRAWLER, ctx -> new AetheriaMobRenderer<>(ctx, new MagmaCrawlerModel(ctx.getPart(MAGMA_CRAWLER_LAYER)), 0.75F, Identifier.of("aetheria", "textures/entity/magma_crawler.png")));
        EntityModelLayerRegistry.registerModelLayer(SOUL_REAPER_LAYER, SoulReaperModel::getTexturedModelData);
        EntityRendererRegistry.register(ModEntities.SOUL_REAPER, ctx -> new AetheriaMobRenderer<>(ctx, new SoulReaperModel(ctx.getPart(SOUL_REAPER_LAYER)), 0.55F, Identifier.of("aetheria", "textures/entity/soul_reaper.png")));
        EntityModelLayerRegistry.registerModelLayer(AETHER_VALKYRIE_LAYER, AetherValkyrieModel::getTexturedModelData);
        EntityRendererRegistry.register(ModEntities.AETHER_VALKYRIE, ctx -> new AetheriaMobRenderer<>(ctx, new AetherValkyrieModel(ctx.getPart(AETHER_VALKYRIE_LAYER)), 0.5F, Identifier.of("aetheria", "textures/entity/aether_valkyrie.png")));
        EntityModelLayerRegistry.registerModelLayer(VOID_WRAITH_LAYER, VoidWraithModel::getTexturedModelData);
        EntityRendererRegistry.register(ModEntities.VOID_WRAITH, ctx -> new AetheriaMobRenderer<>(ctx, new VoidWraithModel(ctx.getPart(VOID_WRAITH_LAYER)), 0.5F, Identifier.of("aetheria", "textures/entity/void_wraith.png")));
        EntityModelLayerRegistry.registerModelLayer(CRYSTAL_GOLEM_LAYER, CrystalGolemModel::getTexturedModelData);
        EntityRendererRegistry.register(ModEntities.CRYSTAL_GOLEM, ctx -> new AetheriaMobRenderer<>(ctx, new CrystalGolemModel(ctx.getPart(CRYSTAL_GOLEM_LAYER)), 0.75F, Identifier.of("aetheria", "textures/entity/crystal_golem.png")));
        EntityModelLayerRegistry.registerModelLayer(GOBLIN_SCOUT_LAYER, GoblinScoutModel::getTexturedModelData);
        EntityRendererRegistry.register(ModEntities.GOBLIN_SCOUT, ctx -> new AetheriaMobRenderer<>(ctx, new GoblinScoutModel(ctx.getPart(GOBLIN_SCOUT_LAYER)), 0.4F, Identifier.of("aetheria", "textures/entity/goblin_scout.png")));
        EntityModelLayerRegistry.registerModelLayer(SHADOW_SKELETON_LAYER, ShadowSkeletonModel::getTexturedModelData);
        EntityRendererRegistry.register(ModEntities.SHADOW_SKELETON, ctx -> new AetheriaMobRenderer<>(ctx, new ShadowSkeletonModel(ctx.getPart(SHADOW_SKELETON_LAYER)), 0.48F, Identifier.of("aetheria", "textures/entity/shadow_skeleton.png")));
        EntityModelLayerRegistry.registerModelLayer(NPC_ELDER_LAYER, NpcElderModel::getTexturedModelData);
        EntityRendererRegistry.register(ModEntities.NPC_ELDER, ctx -> new AetheriaMobRenderer<>(ctx, new NpcElderModel(ctx.getPart(NPC_ELDER_LAYER)), 0.48F, Identifier.of("aetheria", "textures/entity/npc_elder.png")));
        EntityModelLayerRegistry.registerModelLayer(NPC_MERCHANT_LAYER, NpcMerchantModel::getTexturedModelData);
        EntityRendererRegistry.register(ModEntities.NPC_MERCHANT, ctx -> new AetheriaMobRenderer<>(ctx, new NpcMerchantModel(ctx.getPart(NPC_MERCHANT_LAYER)), 0.48F, Identifier.of("aetheria", "textures/entity/npc_merchant.png")));
        EntityModelLayerRegistry.registerModelLayer(NPC_TRAINER_LAYER, NpcTrainerModel::getTexturedModelData);
        EntityRendererRegistry.register(ModEntities.NPC_TRAINER, ctx -> new AetheriaMobRenderer<>(ctx, new NpcTrainerModel(ctx.getPart(NPC_TRAINER_LAYER)), 0.48F, Identifier.of("aetheria", "textures/entity/npc_trainer.png")));

        // 3D worn backpack feature layer attached to all PlayerEntityRenderers (default & slim)
        EntityModelLayerRegistry.registerModelLayer(BACKPACK_LAYER, BackpackFeatureRenderer::getTexturedModelData);
        LivingEntityFeatureRendererRegistrationCallback.EVENT.register((entityType, entityRenderer, registrationHelper, context) -> {
            if (entityRenderer instanceof PlayerEntityRenderer playerRenderer) {
                registrationHelper.register(new BackpackFeatureRenderer(playerRenderer, context.getPart(BACKPACK_LAYER)));
            }
        });
    }
}
