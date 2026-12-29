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
 * AetheriaRPG_RP/models/entity/shadow_queen.geo.json (19 bones, 34 cubes, 128x128 box-UV atlas).
 */
public class ShadowQueenModel extends EntityModel<AetheriaEntityRenderState> {
    private final ModelPart root;
    private final ModelPart vortex1;
    private final ModelPart vortex2;
    private final ModelPart body;
    private final ModelPart head;
    private final ModelPart crownHornL;
    private final ModelPart crownHornR;
    private final ModelPart armL1;
    private final ModelPart armL2;
    private final ModelPart armR1;
    private final ModelPart armR2;
    private final ModelPart bladeFanL;
    private final ModelPart bladeL1;
    private final ModelPart bladeL2;
    private final ModelPart bladeL3;
    private final ModelPart bladeFanR;
    private final ModelPart bladeR1;
    private final ModelPart bladeR2;
    private final ModelPart bladeR3;

    public ShadowQueenModel(ModelPart root) {
        super(root);
        this.root = root.getChild("root");
        this.vortex1 = this.root.getChild("vortex1");
        this.vortex2 = this.vortex1.getChild("vortex2");
        this.body = this.root.getChild("body");
        this.head = this.body.getChild("head");
        this.crownHornL = this.head.getChild("crownHornL");
        this.crownHornR = this.head.getChild("crownHornR");
        this.armL1 = this.body.getChild("armL1");
        this.armL2 = this.body.getChild("armL2");
        this.armR1 = this.body.getChild("armR1");
        this.armR2 = this.body.getChild("armR2");
        this.bladeFanL = this.body.getChild("bladeFanL");
        this.bladeL1 = this.bladeFanL.getChild("bladeL1");
        this.bladeL2 = this.bladeFanL.getChild("bladeL2");
        this.bladeL3 = this.bladeFanL.getChild("bladeL3");
        this.bladeFanR = this.body.getChild("bladeFanR");
        this.bladeR1 = this.bladeFanR.getChild("bladeR1");
        this.bladeR2 = this.bladeFanR.getChild("bladeR2");
        this.bladeR3 = this.bladeFanR.getChild("bladeR3");
    }

    public static TexturedModelData getTexturedModelData() {
        ModelData modelData = new ModelData();
        ModelPartData modelPartData = modelData.getRoot();

        ModelPartData rootData = modelPartData.addChild("root", ModelPartBuilder.create(), ModelTransform.pivot(0.0F, 24.0F, 0.0F));
        ModelPartBuilder vortex1Builder = ModelPartBuilder.create();
        vortex1Builder.uv(0, 0).cuboid(-6.5F, -4.0F, -6.5F, 13.0F, 8.0F, 13.0F);
        vortex1Builder.uv(9, 38).cuboid(-9.0F, -3.0F, -3.0F, 3.0F, 6.0F, 6.0F);
        vortex1Builder.uv(28, 38).cuboid(6.0F, -3.0F, -3.0F, 3.0F, 6.0F, 6.0F);
        vortex1Builder.uv(68, 65).cuboid(-3.0F, -3.0F, -9.0F, 6.0F, 6.0F, 3.0F);
        vortex1Builder.uv(87, 65).cuboid(-3.0F, -3.0F, 6.0F, 6.0F, 6.0F, 3.0F);
        ModelPartData vortex1Data = rootData.addChild("vortex1", vortex1Builder, ModelTransform.pivot(0.0F, -14.0F, 0.0F));
        ModelPartBuilder vortex2Builder = ModelPartBuilder.create();
        vortex2Builder.uv(0, 22).cuboid(-4.5F, -3.0F, -4.5F, 9.0F, 6.0F, 9.0F);
        vortex2Builder.uv(47, 65).cuboid(-2.5F, 2.5F, -2.5F, 5.0F, 4.0F, 5.0F);
        vortex2Builder.uv(106, 65).cuboid(4.25F, -2.0F, -2.0F, 2.0F, 4.0F, 4.0F, new Dilation(0.25F, 0.0F, 0.0F));
        vortex2Builder.uv(0, 76).cuboid(-6.25F, -2.0F, -2.0F, 2.0F, 4.0F, 4.0F, new Dilation(0.25F, 0.0F, 0.0F));
        ModelPartData vortex2Data = vortex1Data.addChild("vortex2", vortex2Builder, ModelTransform.pivot(0.0F, 7.0F, 0.0F));
        ModelPartBuilder bodyBuilder = ModelPartBuilder.create();
        bodyBuilder.uv(0, 53).cuboid(-4.0F, -5.0F, -3.0F, 8.0F, 5.0F, 6.0F);
        bodyBuilder.uv(37, 22).cuboid(-5.0F, -13.0F, -3.5F, 10.0F, 8.0F, 7.0F);
        bodyBuilder.uv(18, 65).cuboid(-6.0F, -19.0F, 1.75F, 12.0F, 7.0F, 2.0F, new Dilation(0.0F, 0.0F, 0.25F));
        bodyBuilder.uv(29, 53).cuboid(5.0F, -15.0F, -3.5F, 5.0F, 4.0F, 7.0F);
        bodyBuilder.uv(54, 53).cuboid(-10.0F, -15.0F, -3.5F, 5.0F, 4.0F, 7.0F);
        ModelPartData bodyData = rootData.addChild("body", bodyBuilder, ModelTransform.pivot(0.0F, -18.0F, 0.0F));
        ModelPartBuilder headBuilder = ModelPartBuilder.create();
        headBuilder.uv(53, 0).cuboid(-4.0F, -8.0F, -4.0F, 8.0F, 8.0F, 8.0F);
        headBuilder.uv(72, 22).cuboid(-4.5F, -8.0F, 2.5F, 9.0F, 12.0F, 3.0F);
        headBuilder.uv(77, 38).cuboid(-4.5F, -9.25F, -4.5F, 9.0F, 2.0F, 9.0F, new Dilation(0.0F, 0.25F, 0.0F));
        headBuilder.uv(31, 76).cuboid(-1.0F, -14.5F, -4.5F, 2.0F, 5.0F, 2.0F);
        ModelPartData headData = bodyData.addChild("head", headBuilder, ModelTransform.pivot(0.0F, -13.0F, 0.0F));
        ModelPartBuilder crownHornLBuilder = ModelPartBuilder.create();
        crownHornLBuilder.uv(0, 65).cuboid(-0.5F, -8.0F, -1.0F, 2.0F, 8.0F, 2.0F);
        ModelPartData crownHornLData = headData.addChild("crownHornL", crownHornLBuilder, ModelTransform.of(4.0F, -8.0F, -1.0F, 0.1745F, 0.0F, -0.4538F));
        ModelPartBuilder crownHornRBuilder = ModelPartBuilder.create();
        crownHornRBuilder.uv(9, 65).cuboid(-1.5F, -8.0F, -1.0F, 2.0F, 8.0F, 2.0F);
        ModelPartData crownHornRData = headData.addChild("crownHornR", crownHornRBuilder, ModelTransform.of(-4.0F, -8.0F, -1.0F, 0.1745F, 0.0F, 0.4538F));
        ModelPartBuilder armL1Builder = ModelPartBuilder.create();
        armL1Builder.uv(47, 38).cuboid(-0.5F, -1.0F, -2.0F, 3.0F, 8.0F, 4.0F);
        armL1Builder.uv(79, 53).cuboid(0.25F, 7.0F, -2.25F, 2.0F, 7.0F, 3.0F, new Dilation(0.25F, 0.0F, 0.25F));
        ModelPartData armL1Data = bodyData.addChild("armL1", armL1Builder, ModelTransform.of(6.5F, -11.0F, 0.0F, 0.0F, 0.0F, 0.2793F));
        ModelPartBuilder armL2Builder = ModelPartBuilder.create();
        armL2Builder.uv(90, 53).cuboid(0.25F, -1.0F, -1.5F, 2.0F, 7.0F, 3.0F, new Dilation(0.25F, 0.0F, 0.0F));
        armL2Builder.uv(13, 76).cuboid(0.5F, 6.0F, -1.75F, 2.0F, 6.0F, 2.0F, new Dilation(0.0F, 0.0F, 0.25F));
        ModelPartData armL2Data = bodyData.addChild("armL2", armL2Builder, ModelTransform.of(6.0F, -6.0F, 1.0F, 0.0F, 0.0F, 0.733F));
        ModelPartBuilder armR1Builder = ModelPartBuilder.create();
        armR1Builder.uv(62, 38).cuboid(-2.5F, -1.0F, -2.0F, 3.0F, 8.0F, 4.0F);
        armR1Builder.uv(101, 53).cuboid(-2.25F, 7.0F, -2.25F, 2.0F, 7.0F, 3.0F, new Dilation(0.25F, 0.0F, 0.25F));
        ModelPartData armR1Data = bodyData.addChild("armR1", armR1Builder, ModelTransform.of(-6.5F, -11.0F, 0.0F, 0.0F, 0.0F, -0.2793F));
        ModelPartBuilder armR2Builder = ModelPartBuilder.create();
        armR2Builder.uv(112, 53).cuboid(-2.25F, -1.0F, -1.5F, 2.0F, 7.0F, 3.0F, new Dilation(0.25F, 0.0F, 0.0F));
        armR2Builder.uv(22, 76).cuboid(-2.5F, 6.0F, -1.75F, 2.0F, 6.0F, 2.0F, new Dilation(0.0F, 0.0F, 0.25F));
        ModelPartData armR2Data = bodyData.addChild("armR2", armR2Builder, ModelTransform.of(-6.0F, -6.0F, 1.0F, 0.0F, 0.0F, -0.733F));
        ModelPartData bladeFanLData = bodyData.addChild("bladeFanL", ModelPartBuilder.create(), ModelTransform.pivot(10.0F, -8.0F, 5.0F));
        ModelPartBuilder bladeL1Builder = ModelPartBuilder.create();
        bladeL1Builder.uv(97, 22).cuboid(0.25F, -11.0F, -1.0F, 2.0F, 13.0F, 2.0F, new Dilation(0.25F, 0.0F, 0.0F));
        ModelPartData bladeL1Data = bladeFanLData.addChild("bladeL1", bladeL1Builder, ModelTransform.of(1.0F, -5.0F, 0.0F, 0.0F, 0.0F, 0.4887F));
        ModelPartBuilder bladeL2Builder = ModelPartBuilder.create();
        bladeL2Builder.uv(86, 0).cuboid(0.25F, -12.0F, -1.0F, 2.0F, 14.0F, 2.0F, new Dilation(0.25F, 0.0F, 0.0F));
        ModelPartData bladeL2Data = bladeFanLData.addChild("bladeL2", bladeL2Builder, ModelTransform.of(2.0F, 0.0F, 0.0F, 0.0F, 0.0F, 1.0123F));
        ModelPartBuilder bladeL3Builder = ModelPartBuilder.create();
        bladeL3Builder.uv(115, 22).cuboid(0.25F, -10.0F, -1.0F, 2.0F, 12.0F, 2.0F, new Dilation(0.25F, 0.0F, 0.0F));
        ModelPartData bladeL3Data = bladeFanLData.addChild("bladeL3", bladeL3Builder, ModelTransform.of(1.0F, 5.0F, 0.0F, 0.0F, 0.0F, 1.5359F));
        ModelPartData bladeFanRData = bodyData.addChild("bladeFanR", ModelPartBuilder.create(), ModelTransform.pivot(-10.0F, -8.0F, 5.0F));
        ModelPartBuilder bladeR1Builder = ModelPartBuilder.create();
        bladeR1Builder.uv(106, 22).cuboid(-2.25F, -11.0F, -1.0F, 2.0F, 13.0F, 2.0F, new Dilation(0.25F, 0.0F, 0.0F));
        ModelPartData bladeR1Data = bladeFanRData.addChild("bladeR1", bladeR1Builder, ModelTransform.of(-1.0F, -5.0F, 0.0F, 0.0F, 0.0F, -0.4887F));
        ModelPartBuilder bladeR2Builder = ModelPartBuilder.create();
        bladeR2Builder.uv(95, 0).cuboid(-2.25F, -12.0F, -1.0F, 2.0F, 14.0F, 2.0F, new Dilation(0.25F, 0.0F, 0.0F));
        ModelPartData bladeR2Data = bladeFanRData.addChild("bladeR2", bladeR2Builder, ModelTransform.of(-2.0F, 0.0F, 0.0F, 0.0F, 0.0F, -1.0123F));
        ModelPartBuilder bladeR3Builder = ModelPartBuilder.create();
        bladeR3Builder.uv(0, 38).cuboid(-2.25F, -10.0F, -1.0F, 2.0F, 12.0F, 2.0F, new Dilation(0.25F, 0.0F, 0.0F));
        ModelPartData bladeR3Data = bladeFanRData.addChild("bladeR3", bladeR3Builder, ModelTransform.of(-1.0F, 5.0F, 0.0F, 0.0F, 0.0F, -1.5359F));

        return TexturedModelData.of(modelData, 128, 128);
    }

    @Override
    public void setAngles(AetheriaEntityRenderState state) {
        super.setAngles(state);
        float t = state.ageInTicks;
        float atk = state.handSwing;

        // Counter-rotating legless shadow vortex tornado
        this.vortex1.yaw += t * 0.095F;
        this.vortex2.yaw -= t * 0.165F;

        // Spectral levitation bob (move whole root so body & vortex stay locked together with zero gap)
        float hover = MathHelper.sin(t * 0.11F) * 1.9F;
        this.root.pivotY += hover;

        // 4 undulating phantom arms
        this.armL1.pitch += MathHelper.sin(t * 0.14F) * 0.22F;
        this.armR1.pitch -= MathHelper.sin(t * 0.14F) * 0.22F;
        this.armL2.pitch += MathHelper.cos(t * 0.16F) * 0.28F;
        this.armR2.pitch -= MathHelper.cos(t * 0.16F) * 0.28F;
        this.armL1.roll -= MathHelper.sin(t * 0.10F) * 0.12F;
        this.armR1.roll += MathHelper.sin(t * 0.10F) * 0.12F;

        // Floating phantom blade fans pulsing behind shoulders
        float fanPulse = MathHelper.sin(t * 0.13F) * 0.16F;
        this.bladeFanL.roll -= fanPulse;
        this.bladeFanR.roll += fanPulse;
        this.bladeFanL.yaw -= MathHelper.cos(t * 0.11F) * 0.14F;
        this.bladeFanR.yaw += MathHelper.cos(t * 0.11F) * 0.14F;

        // Head tracking
        this.head.yaw += state.headYaw * ((float) Math.PI / 180.0F) * 0.70F;
        this.head.pitch += state.headPitch * ((float) Math.PI / 180.0F) * 0.55F;

        // Spectral blade fan sweep on attack
        if (atk > 0.0F) {
            float sweep = MathHelper.sin(atk * (float) Math.PI);
            this.armL1.pitch -= sweep * 1.45F;
            this.armR1.pitch -= sweep * 1.45F;
            this.bladeFanL.yaw += sweep * 0.55F;
            this.bladeFanR.yaw -= sweep * 0.55F;
        } else if (state.attacking) {
            this.armL1.pitch -= 0.45F;
            this.armR1.pitch -= 0.45F;
        }
    }
}
