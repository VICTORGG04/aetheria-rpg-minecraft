package com.aetheria.client.render.model;

import com.aetheria.client.render.AetheriaEntityRenderState;
import net.minecraft.client.model.Dilation;
import net.minecraft.client.model.ModelData;
import net.minecraft.client.model.ModelPart;
import net.minecraft.client.model.ModelPartBuilder;
import net.minecraft.client.model.ModelPartData;
import net.minecraft.client.model.ModelTransform;
import net.minecraft.client.model.TexturedModelData;
import net.minecraft.client.render.entity.model.EntityModel;
import net.minecraft.util.math.MathHelper;

/**
 * Native Minecraft Java Edition 1.21.4 EntityModel converted from
 * AetheriaRPG_RP/models/entity/magma_crawler.geo.json (12 bones, 28 cubes, 128x128 box-UV atlas).
 */
public class MagmaCrawlerModel extends EntityModel<AetheriaEntityRenderState> {
    private final ModelPart root;
    private final ModelPart body;
    private final ModelPart head;
    private final ModelPart mandibleL;
    private final ModelPart mandibleR;
    private final ModelPart abdomen;
    private final ModelPart legL1;
    private final ModelPart legR1;
    private final ModelPart legL2;
    private final ModelPart legR2;
    private final ModelPart legL3;
    private final ModelPart legR3;

    public MagmaCrawlerModel(ModelPart root) {
        super(root);
        this.root = root.getChild("root");
        this.body = this.root.getChild("body");
        this.head = this.body.getChild("head");
        this.mandibleL = this.head.getChild("mandibleL");
        this.mandibleR = this.head.getChild("mandibleR");
        this.abdomen = this.body.getChild("abdomen");
        this.legL1 = this.body.getChild("legL1");
        this.legR1 = this.body.getChild("legR1");
        this.legL2 = this.body.getChild("legL2");
        this.legR2 = this.body.getChild("legR2");
        this.legL3 = this.body.getChild("legL3");
        this.legR3 = this.body.getChild("legR3");
    }

    public static TexturedModelData getTexturedModelData() {
        ModelData modelData = new ModelData();
        ModelPartData modelPartData = modelData.getRoot();

        ModelPartData rootData = modelPartData.addChild("root", ModelPartBuilder.create(), ModelTransform.pivot(0.0F, 24.0F, 0.0F));
        ModelPartBuilder bodyBuilder = ModelPartBuilder.create();
        bodyBuilder.uv(49, 0).cuboid(-5.0F, -3.0F, -5.0F, 10.0F, 5.0F, 10.0F);
        bodyBuilder.uv(0, 21).cuboid(-3.5F, -4.5F, -3.5F, 7.0F, 2.0F, 7.0F);
        ModelPartData bodyData = rootData.addChild("body", bodyBuilder, ModelTransform.pivot(0.0F, -7.0F, 0.0F));
        ModelPartBuilder headBuilder = ModelPartBuilder.create();
        headBuilder.uv(90, 0).cuboid(-4.0F, -3.0F, -5.0F, 8.0F, 5.0F, 5.0F);
        ModelPartData headData = bodyData.addChild("head", headBuilder, ModelTransform.pivot(0.0F, 0.0F, -5.0F));
        ModelPartData mandibleLData = headData.addChild("mandibleL", ModelPartBuilder.create(), ModelTransform.pivot(2.5F, 1.0F, -5.0F));
        mandibleLData.addChild("mandibleL_c0", ModelPartBuilder.create().uv(111, 21).cuboid(-1.0F, -0.75F, -3.75F, 2.0F, 2.0F, 4.0F, new Dilation(0.0F, 0.25F, 0.25F)), ModelTransform.of(0.0F, 0.0F, 0.0F, 0.0F, -0.2443F, 0.0F));
        ModelPartData mandibleRData = headData.addChild("mandibleR", ModelPartBuilder.create(), ModelTransform.pivot(-2.5F, 1.0F, -5.0F));
        mandibleRData.addChild("mandibleR_c0", ModelPartBuilder.create().uv(0, 31).cuboid(-1.0F, -0.75F, -3.75F, 2.0F, 2.0F, 4.0F, new Dilation(0.0F, 0.25F, 0.25F)), ModelTransform.of(0.0F, 0.0F, 0.0F, 0.0F, 0.2443F, 0.0F));
        ModelPartBuilder abdomenBuilder = ModelPartBuilder.create();
        abdomenBuilder.uv(0, 0).cuboid(-6.0F, -5.5F, 0.0F, 12.0F, 8.0F, 12.0F);
        abdomenBuilder.uv(96, 21).cuboid(-2.0F, -8.75F, 2.0F, 4.0F, 3.0F, 3.0F, new Dilation(0.0F, 0.25F, 0.0F));
        abdomenBuilder.uv(83, 21).cuboid(-1.5F, -9.75F, 7.0F, 3.0F, 4.0F, 3.0F, new Dilation(0.0F, 0.25F, 0.0F));
        abdomenBuilder.uv(13, 31).cuboid(-4.5F, -7.0F, 4.5F, 2.0F, 3.0F, 2.0F);
        abdomenBuilder.uv(22, 31).cuboid(2.5F, -7.0F, 4.5F, 2.0F, 3.0F, 2.0F);
        ModelPartData abdomenData = bodyData.addChild("abdomen", abdomenBuilder, ModelTransform.pivot(0.0F, -1.0F, 5.0F));
        ModelPartBuilder legL1Builder = ModelPartBuilder.create();
        legL1Builder.uv(19, 38).cuboid(6.9F, 5.0F, -0.4F, 1.0F, 2.0F, 1.0F, new Dilation(0.4F, 0.0F, 0.4F));
        ModelPartData legL1Data = bodyData.addChild("legL1", legL1Builder, ModelTransform.pivot(5.0F, 0.0F, -3.5F));
        legL1Data.addChild("legL1_c0", ModelPartBuilder.create().uv(31, 31).cuboid(0.0F, -1.6F, -0.9F, 7.0F, 2.0F, 2.0F, new Dilation(0.0F, 0.1F, 0.1F)), ModelTransform.of(0.0F, 0.0F, 0.0F, 0.0F, 0.384F, 0.3491F));
        legL1Data.addChild("legL1_c1", ModelPartBuilder.create().uv(29, 21).cuboid(-0.4F, -0.75F, -0.9F, 2.0F, 7.0F, 2.0F, new Dilation(0.1F, 0.25F, 0.1F)), ModelTransform.of(6.0F, 0.0F, 0.0F, 0.0F, 0.384F, -0.2793F));
        ModelPartBuilder legR1Builder = ModelPartBuilder.create();
        legR1Builder.uv(24, 38).cuboid(-7.9F, 5.0F, -0.4F, 1.0F, 2.0F, 1.0F, new Dilation(0.4F, 0.0F, 0.4F));
        ModelPartData legR1Data = bodyData.addChild("legR1", legR1Builder, ModelTransform.pivot(-5.0F, 0.0F, -3.5F));
        legR1Data.addChild("legR1_c0", ModelPartBuilder.create().uv(50, 31).cuboid(-7.0F, -1.6F, -0.9F, 7.0F, 2.0F, 2.0F, new Dilation(0.0F, 0.1F, 0.1F)), ModelTransform.of(0.0F, 0.0F, 0.0F, 0.0F, -0.384F, -0.3491F));
        legR1Data.addChild("legR1_c1", ModelPartBuilder.create().uv(38, 21).cuboid(-1.6F, -0.75F, -0.9F, 2.0F, 7.0F, 2.0F, new Dilation(0.1F, 0.25F, 0.1F)), ModelTransform.of(-6.0F, 0.0F, 0.0F, 0.0F, -0.384F, 0.2793F));
        ModelPartBuilder legL2Builder = ModelPartBuilder.create();
        legL2Builder.uv(29, 38).cuboid(6.9F, 5.0F, -0.4F, 1.0F, 2.0F, 1.0F, new Dilation(0.4F, 0.0F, 0.4F));
        ModelPartData legL2Data = bodyData.addChild("legL2", legL2Builder, ModelTransform.pivot(5.0F, 0.0F, 0.5F));
        legL2Data.addChild("legL2_c0", ModelPartBuilder.create().uv(69, 31).cuboid(0.0F, -1.6F, -0.9F, 7.0F, 2.0F, 2.0F, new Dilation(0.0F, 0.1F, 0.1F)), ModelTransform.of(0.0F, 0.0F, 0.0F, 0.0F, 0.0F, 0.3491F));
        legL2Data.addChild("legL2_c1", ModelPartBuilder.create().uv(47, 21).cuboid(-0.4F, -0.75F, -0.9F, 2.0F, 7.0F, 2.0F, new Dilation(0.1F, 0.25F, 0.1F)), ModelTransform.of(6.0F, 0.0F, 0.0F, 0.0F, 0.0F, -0.2793F));
        ModelPartBuilder legR2Builder = ModelPartBuilder.create();
        legR2Builder.uv(34, 38).cuboid(-7.9F, 5.0F, -0.4F, 1.0F, 2.0F, 1.0F, new Dilation(0.4F, 0.0F, 0.4F));
        ModelPartData legR2Data = bodyData.addChild("legR2", legR2Builder, ModelTransform.pivot(-5.0F, 0.0F, 0.5F));
        legR2Data.addChild("legR2_c0", ModelPartBuilder.create().uv(88, 31).cuboid(-7.0F, -1.6F, -0.9F, 7.0F, 2.0F, 2.0F, new Dilation(0.0F, 0.1F, 0.1F)), ModelTransform.of(0.0F, 0.0F, 0.0F, 0.0F, 0.0F, -0.3491F));
        legR2Data.addChild("legR2_c1", ModelPartBuilder.create().uv(56, 21).cuboid(-1.6F, -0.75F, -0.9F, 2.0F, 7.0F, 2.0F, new Dilation(0.1F, 0.25F, 0.1F)), ModelTransform.of(-6.0F, 0.0F, 0.0F, 0.0F, 0.0F, 0.2793F));
        ModelPartBuilder legL3Builder = ModelPartBuilder.create();
        legL3Builder.uv(39, 38).cuboid(6.9F, 5.0F, -0.4F, 1.0F, 2.0F, 1.0F, new Dilation(0.4F, 0.0F, 0.4F));
        ModelPartData legL3Data = bodyData.addChild("legL3", legL3Builder, ModelTransform.pivot(5.0F, 0.0F, 4.5F));
        legL3Data.addChild("legL3_c0", ModelPartBuilder.create().uv(107, 31).cuboid(0.0F, -1.6F, -0.9F, 7.0F, 2.0F, 2.0F, new Dilation(0.0F, 0.1F, 0.1F)), ModelTransform.of(0.0F, 0.0F, 0.0F, 0.0F, -0.4189F, 0.3491F));
        legL3Data.addChild("legL3_c1", ModelPartBuilder.create().uv(65, 21).cuboid(-0.4F, -0.75F, -0.9F, 2.0F, 7.0F, 2.0F, new Dilation(0.1F, 0.25F, 0.1F)), ModelTransform.of(6.0F, 0.0F, 0.0F, 0.0F, -0.4189F, -0.2793F));
        ModelPartBuilder legR3Builder = ModelPartBuilder.create();
        legR3Builder.uv(44, 38).cuboid(-7.9F, 5.0F, -0.4F, 1.0F, 2.0F, 1.0F, new Dilation(0.4F, 0.0F, 0.4F));
        ModelPartData legR3Data = bodyData.addChild("legR3", legR3Builder, ModelTransform.pivot(-5.0F, 0.0F, 4.5F));
        legR3Data.addChild("legR3_c0", ModelPartBuilder.create().uv(0, 38).cuboid(-7.0F, -1.6F, -0.9F, 7.0F, 2.0F, 2.0F, new Dilation(0.0F, 0.1F, 0.1F)), ModelTransform.of(0.0F, 0.0F, 0.0F, 0.0F, 0.4189F, -0.3491F));
        legR3Data.addChild("legR3_c1", ModelPartBuilder.create().uv(74, 21).cuboid(-1.6F, -0.75F, -0.9F, 2.0F, 7.0F, 2.0F, new Dilation(0.1F, 0.25F, 0.1F)), ModelTransform.of(-6.0F, 0.0F, 0.0F, 0.0F, 0.4189F, 0.2793F));

        return TexturedModelData.of(modelData, 128, 128);
    }

    @Override
    public void setAngles(AetheriaEntityRenderState state) {
        super.setAngles(state);
        float t = state.ageInTicks;
        float swing = state.limbSwing;
        float speed = state.limbSwingAmount;
        float atk = state.handSwing;

        // Authentic 6-leg alternating tripod arachnid gait
        float phaseA = MathHelper.sin(swing * 1.35F) * 0.42F * speed;
        float phaseB = -phaseA;
        float liftA = Math.abs(MathHelper.cos(swing * 1.35F)) * 0.22F * speed;
        float liftB = Math.abs(MathHelper.sin(swing * 1.35F)) * 0.22F * speed;

        this.legL1.yaw += phaseA;
        this.legL1.roll -= liftA;
        this.legR2.yaw -= phaseA;
        this.legR2.roll += liftA;
        this.legL3.yaw += phaseA;
        this.legL3.roll -= liftA;

        this.legR1.yaw -= phaseB;
        this.legR1.roll += liftB;
        this.legL2.yaw += phaseB;
        this.legL2.roll -= liftB;
        this.legR3.yaw -= phaseB;
        this.legR3.roll += liftB;

        // Pulsing magma abdomen & head tracking
        this.abdomen.pitch += MathHelper.sin(t * 0.16F) * 0.07F;
        this.abdomen.yaw += MathHelper.cos(swing * 0.9F) * 0.09F * speed;
        this.head.yaw += state.headYaw * ((float) Math.PI / 180.0F) * 0.60F;
        this.head.pitch += state.headPitch * ((float) Math.PI / 180.0F) * 0.45F;

        // Snapping mandibles
        float snap = atk > 0.0F
            ? MathHelper.sin(atk * (float) Math.PI) * 0.55F
            : MathHelper.sin(t * 0.18F) * 0.12F;
        this.mandibleL.yaw -= snap;
        this.mandibleR.yaw += snap;
    }
}
