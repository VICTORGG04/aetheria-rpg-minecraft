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
 * AetheriaRPG_RP/models/entity/ancient_golem.geo.json (10 bones, 36 cubes, 256x256 box-UV atlas).
 */
public class AncientGolemModel extends EntityModel<AetheriaEntityRenderState> {
    private final ModelPart root;
    private final ModelPart body;
    private final ModelPart core;
    private final ModelPart head;
    private final ModelPart leftArm;
    private final ModelPart rightArm;
    private final ModelPart hammer;
    private final ModelPart leftLeg;
    private final ModelPart rightLeg;
    private final ModelPart orbitRing;

    public AncientGolemModel(ModelPart root) {
        super(root);
        this.root = root.getChild("root");
        this.body = this.root.getChild("body");
        this.core = this.body.getChild("core");
        this.head = this.body.getChild("head");
        this.leftArm = this.body.getChild("leftArm");
        this.rightArm = this.body.getChild("rightArm");
        this.hammer = this.rightArm.getChild("hammer");
        this.leftLeg = this.root.getChild("leftLeg");
        this.rightLeg = this.root.getChild("rightLeg");
        this.orbitRing = this.body.getChild("orbitRing");
    }

    public static TexturedModelData getTexturedModelData() {
        ModelData modelData = new ModelData();
        ModelPartData modelPartData = modelData.getRoot();

        ModelPartData rootData = modelPartData.addChild("root", ModelPartBuilder.create(), ModelTransform.pivot(0.0F, 24.0F, 0.0F));
        ModelPartBuilder bodyBuilder = ModelPartBuilder.create();
        bodyBuilder.uv(70, 75).cuboid(-9.0F, -4.0F, -5.0F, 18.0F, 5.0F, 10.0F);
        bodyBuilder.uv(63, 0).cuboid(5.0F, -17.0F, -6.0F, 7.0F, 13.0F, 12.0F);
        bodyBuilder.uv(102, 0).cuboid(-12.0F, -17.0F, -6.0F, 7.0F, 13.0F, 12.0F);
        bodyBuilder.uv(162, 55).cuboid(-12.0F, -22.0F, -6.0F, 24.0F, 5.0F, 12.0F);
        bodyBuilder.uv(127, 55).cuboid(-6.0F, -17.0F, 3.0F, 12.0F, 13.0F, 5.0F);
        bodyBuilder.uv(114, 93).cuboid(-8.0F, -25.0F, 3.0F, 16.0F, 6.0F, 6.0F);
        bodyBuilder.uv(0, 32).cuboid(11.0F, -23.0F, -7.0F, 9.0F, 8.0F, 14.0F);
        bodyBuilder.uv(93, 93).cuboid(14.0F, -30.0F, -3.0F, 4.0F, 7.0F, 6.0F);
        bodyBuilder.uv(192, 0).cuboid(-20.0F, -24.0F, -7.0F, 9.0F, 9.0F, 14.0F);
        bodyBuilder.uv(70, 93).cuboid(-19.0F, -32.0F, -3.0F, 5.0F, 8.0F, 6.0F);
        bodyBuilder.uv(0, 108).cuboid(-5.0F, -6.0F, -7.0F, 10.0F, 3.0F, 2.0F);
        ModelPartData bodyData = rootData.addChild("body", bodyBuilder, ModelTransform.pivot(0.0F, -14.0F, 0.0F));
        ModelPartBuilder coreBuilder = ModelPartBuilder.create();
        coreBuilder.uv(41, 93).cuboid(-3.5F, -4.0F, -3.5F, 7.0F, 7.0F, 7.0F);
        coreBuilder.uv(208, 93).cuboid(-2.0F, -6.25F, -2.0F, 4.0F, 2.0F, 4.0F, new Dilation(0.0F, 0.25F, 0.0F));
        coreBuilder.uv(225, 93).cuboid(-2.0F, 3.25F, -2.0F, 4.0F, 2.0F, 4.0F, new Dilation(0.0F, 0.25F, 0.0F));
        ModelPartData coreData = bodyData.addChild("core", coreBuilder, ModelTransform.pivot(0.0F, -10.0F, -1.0F));
        ModelPartBuilder headBuilder = ModelPartBuilder.create();
        headBuilder.uv(0, 55).cuboid(-5.0F, -9.0F, -5.0F, 10.0F, 9.0F, 10.0F);
        headBuilder.uv(195, 75).cuboid(-6.0F, -10.0F, -6.0F, 12.0F, 3.0F, 11.0F);
        headBuilder.uv(178, 93).cuboid(4.0F, -14.0F, -2.0F, 3.0F, 5.0F, 4.0F);
        headBuilder.uv(193, 93).cuboid(-7.0F, -14.0F, -2.0F, 3.0F, 5.0F, 4.0F);
        ModelPartData headData = bodyData.addChild("head", headBuilder, ModelTransform.pivot(0.0F, -21.0F, -3.0F));
        ModelPartBuilder leftArmBuilder = ModelPartBuilder.create();
        leftArmBuilder.uv(158, 32).cuboid(-2.0F, 0.0F, -4.0F, 7.0F, 13.0F, 8.0F);
        leftArmBuilder.uv(47, 32).cuboid(-2.5F, 13.0F, -5.5F, 8.0F, 12.0F, 10.0F);
        leftArmBuilder.uv(0, 93).cuboid(-3.0F, 14.0F, -6.0F, 9.0F, 3.0F, 11.0F);
        ModelPartData leftArmData = bodyData.addChild("leftArm", leftArmBuilder, ModelTransform.pivot(15.0F, -16.0F, 0.0F));
        ModelPartBuilder rightArmBuilder = ModelPartBuilder.create();
        rightArmBuilder.uv(123, 32).cuboid(-6.0F, 0.0F, -4.5F, 8.0F, 12.0F, 9.0F);
        rightArmBuilder.uv(84, 32).cuboid(-7.0F, 12.0F, -5.0F, 9.0F, 11.0F, 10.0F);
        ModelPartData rightArmData = bodyData.addChild("rightArm", rightArmBuilder, ModelTransform.pivot(-15.0F, -16.0F, 0.0F));
        ModelPartBuilder hammerBuilder = ModelPartBuilder.create();
        hammerBuilder.uv(0, 0).cuboid(-1.5F, -1.0F, -20.0F, 3.0F, 3.0F, 28.0F);
        hammerBuilder.uv(141, 0).cuboid(-7.0F, -6.0F, -27.0F, 14.0F, 13.0F, 11.0F);
        hammerBuilder.uv(189, 32).cuboid(-8.0F, -5.0F, -26.0F, 2.0F, 11.0F, 9.0F);
        hammerBuilder.uv(212, 32).cuboid(6.0F, -5.0F, -26.0F, 2.0F, 11.0F, 9.0F);
        hammerBuilder.uv(159, 93).cuboid(-2.0F, -11.0F, -24.0F, 4.0F, 5.0F, 5.0F);
        ModelPartData hammerData = rightArmData.addChild("hammer", hammerBuilder, ModelTransform.pivot(-3.0F, 20.0F, -2.0F));
        ModelPartBuilder leftLegBuilder = ModelPartBuilder.create();
        leftLegBuilder.uv(0, 75).cuboid(-4.0F, 0.0F, -5.0F, 8.0F, 8.0F, 9.0F);
        leftLegBuilder.uv(41, 55).cuboid(-4.5F, 8.0F, -7.0F, 9.0F, 6.0F, 12.0F);
        ModelPartData leftLegData = rootData.addChild("leftLeg", leftLegBuilder, ModelTransform.pivot(7.0F, -14.0F, 1.0F));
        ModelPartBuilder rightLegBuilder = ModelPartBuilder.create();
        rightLegBuilder.uv(35, 75).cuboid(-4.0F, 0.0F, -5.0F, 8.0F, 8.0F, 9.0F);
        rightLegBuilder.uv(84, 55).cuboid(-4.5F, 8.0F, -7.0F, 9.0F, 6.0F, 12.0F);
        ModelPartData rightLegData = rootData.addChild("rightLeg", rightLegBuilder, ModelTransform.pivot(-7.0F, -14.0F, 1.0F));
        ModelPartBuilder orbitRingBuilder = ModelPartBuilder.create();
        orbitRingBuilder.uv(127, 75).cuboid(-2.0F, -7.0F, -24.0F, 4.0F, 11.0F, 4.0F);
        orbitRingBuilder.uv(144, 75).cuboid(-2.0F, -7.0F, 20.0F, 4.0F, 11.0F, 4.0F);
        orbitRingBuilder.uv(161, 75).cuboid(20.0F, -7.0F, -2.0F, 4.0F, 11.0F, 4.0F);
        orbitRingBuilder.uv(178, 75).cuboid(-24.0F, -7.0F, -2.0F, 4.0F, 11.0F, 4.0F);
        ModelPartData orbitRingData = bodyData.addChild("orbitRing", orbitRingBuilder, ModelTransform.pivot(0.0F, -10.0F, 0.0F));

        return TexturedModelData.of(modelData, 256, 256);
    }

    @Override
    public void setAngles(AetheriaEntityRenderState state) {
        super.setAngles(state);
        float t = state.ageInTicks;
        float swing = state.limbSwing;
        float speed = state.limbSwingAmount;
        float atk = state.handSwing;

        // 360-degree spinning floating runestone halo + counter-spinning core
        this.orbitRing.yaw += t * 0.078F;
        this.orbitRing.pivotY += MathHelper.sin(t * 0.10F) * 1.6F;
        this.core.yaw -= t * 0.085F;
        this.core.pivotY += MathHelper.sin(t * 0.16F) * 1.0F;

        // Breathing & heavy titan stride (clamped so torso stays seated on hips with zero gap)
        this.body.pivotY += MathHelper.sin(t * 0.08F) * 0.35F;
        this.body.roll += MathHelper.sin(swing * 0.55F) * 0.035F * speed;
        this.leftLeg.pitch += MathHelper.cos(swing * 0.55F) * 0.45F * speed;
        this.rightLeg.pitch -= MathHelper.cos(swing * 0.55F) * 0.45F * speed;
        this.leftArm.pitch -= MathHelper.cos(swing * 0.55F) * 0.40F * speed;
        this.rightArm.pitch += MathHelper.cos(swing * 0.55F) * 0.35F * speed;

        // Head tracking
        this.head.yaw += state.headYaw * ((float) Math.PI / 180.0F) * 0.65F;
        this.head.pitch += state.headPitch * ((float) Math.PI / 180.0F) * 0.50F;

        // Massive seismic hammer slam
        if (atk > 0.0F) {
            float slam = MathHelper.sin(atk * (float) Math.PI);
            this.rightArm.pitch -= slam * 2.15F;
            this.hammer.pitch += slam * 0.45F;
            this.body.pitch += slam * 0.22F;
        } else if (state.attacking) {
            this.rightArm.pitch -= 0.45F + MathHelper.sin(t * 0.25F) * 0.25F;
        }
    }
}
