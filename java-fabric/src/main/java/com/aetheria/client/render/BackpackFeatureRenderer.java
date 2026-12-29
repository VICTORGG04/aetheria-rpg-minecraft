package com.aetheria.client.render;

import com.aetheria.registry.BackpackItems;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.model.Dilation;
import net.minecraft.client.model.ModelData;
import net.minecraft.client.model.ModelPart;
import net.minecraft.client.model.ModelPartBuilder;
import net.minecraft.client.model.ModelPartData;
import net.minecraft.client.model.ModelTransform;
import net.minecraft.client.model.TexturedModelData;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.client.render.OverlayTexture;
import net.minecraft.client.render.RenderLayer;
import net.minecraft.client.render.VertexConsumer;
import net.minecraft.client.render.VertexConsumerProvider;
import net.minecraft.client.render.entity.feature.FeatureRenderer;
import net.minecraft.client.render.entity.feature.FeatureRendererContext;
import net.minecraft.client.render.entity.model.PlayerEntityModel;
import net.minecraft.client.render.entity.state.PlayerEntityRenderState;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.entity.Entity;
import net.minecraft.util.Identifier;

/**
 * 3D worn voxel backpack feature renderer attached to the player's torso.
 * Uses the exact 64x64 UV contract for assets/aetheria/textures/entity/backpack/<tier>.png:
 * - main_body   (8x10x4): uv(0, 0)
 * - top_flap    (8x3x4):  uv(24, 0)
 * - front_pouch (6x5x2):  uv(0, 16)
 * - side_pocket (2x6x3):  uv(24, 16)
 * - strap       (2x10x1): uv(0, 28)
 */
public class BackpackFeatureRenderer extends FeatureRenderer<PlayerEntityRenderState, PlayerEntityModel> {

    private final ModelPart root;

    public BackpackFeatureRenderer(
            FeatureRendererContext<PlayerEntityRenderState, PlayerEntityModel> context,
            ModelPart root
    ) {
        super(context);
        this.root = root;
    }

    public static TexturedModelData getTexturedModelData() {
        ModelData modelData = new ModelData();
        ModelPartData root = modelData.getRoot();

        // Main backpack body (8x10x4) resting cleanly behind the player's torso (z >= +2.0F)
        root.addChild(
                "main_body",
                ModelPartBuilder.create()
                        .uv(0, 0)
                        .cuboid(-4.0F, 1.0F, 2.0F, 8.0F, 10.0F, 4.0F, Dilation.NONE),
                ModelTransform.NONE
        );

        // Top lid / brass-rimmed flap (8x3x4) slightly proud over top of main body
        root.addChild(
                "top_flap",
                ModelPartBuilder.create()
                        .uv(24, 0)
                        .cuboid(-4.0F, 0.5F, 2.0F, 8.0F, 3.0F, 4.0F, new Dilation(0.18F)),
                ModelTransform.NONE
        );

        // Rear/outer front pouch (6x5x2) with clips
        root.addChild(
                "front_pouch",
                ModelPartBuilder.create()
                        .uv(0, 16)
                        .cuboid(-3.0F, 5.25F, 6.0F, 6.0F, 5.0F, 2.0F, Dilation.NONE),
                ModelTransform.NONE
        );

        // Left & right side pockets (2x6x3)
        root.addChild(
                "left_pocket",
                ModelPartBuilder.create()
                        .uv(24, 16)
                        .cuboid(4.0F, 4.5F, 2.5F, 2.0F, 6.0F, 3.0F, Dilation.NONE),
                ModelTransform.NONE
        );
        root.addChild(
                "right_pocket",
                ModelPartBuilder.create()
                        .uv(24, 16)
                        .mirrored()
                        .cuboid(-6.0F, 4.5F, 2.5F, 2.0F, 6.0F, 3.0F, Dilation.NONE),
                ModelTransform.NONE
        );

        // Shoulder straps (2x10x1) hugging the torso
        root.addChild(
                "left_strap",
                ModelPartBuilder.create()
                        .uv(0, 28)
                        .cuboid(2.1F, 0.5F, 1.35F, 2.0F, 10.0F, 1.0F, Dilation.NONE),
                ModelTransform.NONE
        );
        root.addChild(
                "right_strap",
                ModelPartBuilder.create()
                        .uv(0, 28)
                        .mirrored()
                        .cuboid(-4.1F, 0.5F, 1.35F, 2.0F, 10.0F, 1.0F, Dilation.NONE),
                ModelTransform.NONE
        );

        return TexturedModelData.of(modelData, 64, 64);
    }

    @Override
    public void render(
            MatrixStack matrices,
            VertexConsumerProvider vertexConsumers,
            int light,
            PlayerEntityRenderState state,
            float limbAngle,
            float limbDistance
    ) {
        if (state == null || state.invisible || state.spectator) {
            return;
        }

        MinecraftClient client = MinecraftClient.getInstance();
        if (client == null || client.world == null) {
            return;
        }

        Entity entity = client.world.getEntityById(state.id);
        if (!(entity instanceof AbstractClientPlayerEntity player)) {
            return;
        }

        BackpackItems.BackpackTier tier = BackpackItems.findCarriedBackpackTier(player);
        if (tier == null) {
            return;
        }

        matrices.push();
        this.getContextModel().body.rotate(matrices);
        // Push back slightly when wearing chest armor so the backpack sits outside the plate cleanly
        if (state.equippedChestStack != null && !state.equippedChestStack.isEmpty()) {
            matrices.translate(0.0F, 0.0F, 0.0625F);
        }

        Identifier texture = tier.getEntityTexture();
        VertexConsumer consumer = vertexConsumers.getBuffer(RenderLayer.getEntityCutoutNoCull(texture));
        this.root.render(matrices, consumer, light, OverlayTexture.DEFAULT_UV);
        matrices.pop();
    }
}
