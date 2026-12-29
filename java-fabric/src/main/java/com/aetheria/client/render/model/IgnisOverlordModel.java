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
 * AetheriaRPG_RP/models/entity/ignis_overlord.geo.json (17 bones, 37 cubes, 256x256 box-UV atlas).
 */
public class IgnisOverlordModel extends EntityModel<AetheriaEntityRenderState> {
    private final ModelPart root;
    private final ModelPart body;
    private final ModelPart head;
    private final ModelPart jaw;
    private final ModelPart hornL1;
    private final ModelPart hornR1;
    private final ModelPart hornL2;
    private final ModelPart hornR2;
    private final ModelPart leftWing;
    private final ModelPart rightWing;
    private final ModelPart leftArm;
    private final ModelPart rightArm;
    private final ModelPart magmaBlade;
    private final ModelPart leftLeg;
    private final ModelPart rightLeg;
    private final ModelPart tail1;
    private final ModelPart tail2;

    public IgnisOverlordModel(ModelPart root) {
        super(root);
        this.root = root.getChild("root");
        this.body = this.root.getChild("body");
        this.head = this.body.getChild("head");
        this.jaw = this.head.getChild("jaw");
        this.hornL1 = this.head.getChild("hornL1");
        this.hornR1 = this.head.getChild("hornR1");
        this.hornL2 = this.head.getChild("hornL2");
        this.hornR2 = this.head.getChild("hornR2");
        this.leftWing = this.body.getChild("leftWing");
        this.rightWing = this.body.getChild("rightWing");
        this.leftArm = this.body.getChild("leftArm");
        this.rightArm = this.body.getChild("rightArm");
        this.magmaBlade = this.rightArm.getChild("magmaBlade");
        this.leftLeg = this.root.getChild("leftLeg");
        this.rightLeg = this.root.getChild("rightLeg");
        this.tail1 = this.body.getChild("tail1");
        this.tail2 = this.tail1.getChild("tail2");
    }

    public static TexturedModelData getTexturedModelData() {
        ModelData modelData = new ModelData();
        ModelPartData modelPartData = modelData.getRoot();

        ModelPartData rootData = modelPartData.addChild("root", ModelPartBuilder.create(), ModelTransform.pivot(0.0F, 24.0F, 0.0F));
        ModelPartBuilder bodyBuilder = ModelPartBuilder.create();
        bodyBuilder.uv(108, 47).cuboid(-7.0F, -4.0F, -4.5F, 14.0F, 5.0F, 9.0F);
        bodyBuilder.uv(55, 0).cuboid(-4.5F, -17.0F, -3.5F, 9.0F, 13.0F, 7.0F);
        bodyBuilder.uv(0, 28).cuboid(-3.0F, -18.0F, 3.0F, 6.0F, 14.0F, 4.0F);
        bodyBuilder.uv(217, 47).cuboid(4.0F, -8.0F, -5.5F, 4.0F, 3.0F, 10.0F);
        bodyBuilder.uv(0, 63).cuboid(-8.0F, -8.0F, -5.5F, 4.0F, 3.0F, 10.0F);
        bodyBuilder.uv(155, 47).cuboid(4.75F, -13.25F, -6.0F, 4.0F, 3.0F, 11.0F, new Dilation(0.25F, 0.25F, 0.0F));
        bodyBuilder.uv(186, 47).cuboid(-8.75F, -13.25F, -6.0F, 4.0F, 3.0F, 11.0F, new Dilation(0.25F, 0.25F, 0.0F));
        bodyBuilder.uv(62, 28).cuboid(-11.0F, -19.0F, -5.5F, 22.0F, 5.0F, 11.0F);
        ModelPartData bodyData = rootData.addChild("body", bodyBuilder, ModelTransform.pivot(0.0F, -15.0F, 0.0F));
        ModelPartBuilder headBuilder = ModelPartBuilder.create();
        headBuilder.uv(21, 28).cuboid(-5.0F, -7.0F, -6.0F, 10.0F, 7.0F, 10.0F);
        headBuilder.uv(86, 63).cuboid(-3.5F, -5.25F, -11.0F, 7.0F, 4.0F, 6.0F, new Dilation(0.0F, 0.25F, 0.0F));
        ModelPartData headData = bodyData.addChild("head", headBuilder, ModelTransform.pivot(0.0F, -19.0F, -3.0F));
        ModelPartBuilder jawBuilder = ModelPartBuilder.create();
        jawBuilder.uv(55, 63).cuboid(-3.5F, 0.0F, -7.5F, 7.0F, 3.0F, 8.0F);
        ModelPartData jawData = headData.addChild("jaw", jawBuilder, ModelTransform.pivot(0.0F, -1.0F, -3.0F));
        ModelPartBuilder hornL1Builder = ModelPartBuilder.create();
        hornL1Builder.uv(29, 63).cuboid(-1.0F, -10.0F, -1.5F, 3.0F, 10.0F, 3.0F);
        ModelPartData hornL1Data = headData.addChild("hornL1", hornL1Builder, ModelTransform.of(4.5F, -6.0F, -2.0F, 0.384F, 0.0F, -0.5585F));
        ModelPartBuilder hornR1Builder = ModelPartBuilder.create();
        hornR1Builder.uv(42, 63).cuboid(-2.0F, -10.0F, -1.5F, 3.0F, 10.0F, 3.0F);
        ModelPartData hornR1Data = headData.addChild("hornR1", hornR1Builder, ModelTransform.of(-4.5F, -6.0F, -2.0F, 0.384F, 0.0F, 0.5585F));
        ModelPartBuilder hornL2Builder = ModelPartBuilder.create();
        hornL2Builder.uv(138, 63).cuboid(-0.75F, -8.0F, -0.75F, 2.0F, 8.0F, 2.0F, new Dilation(0.25F, 0.0F, 0.25F));
        ModelPartData hornL2Data = headData.addChild("hornL2", hornL2Builder, ModelTransform.of(3.0F, -6.0F, 2.0F, 0.7854F, 0.0F, -0.2443F));
        ModelPartBuilder hornR2Builder = ModelPartBuilder.create();
        hornR2Builder.uv(147, 63).cuboid(-1.25F, -8.0F, -0.75F, 2.0F, 8.0F, 2.0F, new Dilation(0.25F, 0.0F, 0.25F));
        ModelPartData hornR2Data = headData.addChild("hornR2", hornR2Builder, ModelTransform.of(-3.0F, -6.0F, 2.0F, 0.7854F, 0.0F, 0.2443F));
        ModelPartBuilder leftWingBuilder = ModelPartBuilder.create();
        leftWingBuilder.uv(197, 63).cuboid(0.0F, -3.0F, -0.5F, 16.0F, 3.0F, 3.0F);
        leftWingBuilder.uv(164, 28).cuboid(1.0F, -1.0F, 0.75F, 14.0F, 15.0F, 1.0F, new Dilation(0.0F, 0.0F, 0.25F));
        leftWingBuilder.uv(88, 0).cuboid(14.0F, -1.0F, 0.75F, 12.0F, 19.0F, 1.0F, new Dilation(0.0F, 0.0F, 0.25F));
        leftWingBuilder.uv(171, 63).cuboid(15.0F, -7.0F, -0.5F, 3.0F, 6.0F, 3.0F);
        ModelPartData leftWingData = bodyData.addChild("leftWing", leftWingBuilder, ModelTransform.of(5.0F, -16.0F, 5.0F, 0.0F, -0.2793F, 0.1396F));
        ModelPartBuilder rightWingBuilder = ModelPartBuilder.create();
        rightWingBuilder.uv(0, 77).cuboid(-16.0F, -3.0F, -0.5F, 16.0F, 3.0F, 3.0F);
        rightWingBuilder.uv(195, 28).cuboid(-15.0F, -1.0F, 0.75F, 14.0F, 15.0F, 1.0F, new Dilation(0.0F, 0.0F, 0.25F));
        rightWingBuilder.uv(115, 0).cuboid(-26.0F, -1.0F, 0.75F, 12.0F, 19.0F, 1.0F, new Dilation(0.0F, 0.0F, 0.25F));
        rightWingBuilder.uv(184, 63).cuboid(-18.0F, -7.0F, -0.5F, 3.0F, 6.0F, 3.0F);
        ModelPartData rightWingData = bodyData.addChild("rightWing", rightWingBuilder, ModelTransform.of(-5.0F, -16.0F, 5.0F, 0.0F, 0.2793F, -0.1396F));
        ModelPartBuilder leftArmBuilder = ModelPartBuilder.create();
        leftArmBuilder.uv(142, 0).cuboid(-1.0F, -1.0F, -3.5F, 6.0F, 12.0F, 7.0F);
        leftArmBuilder.uv(196, 0).cuboid(-0.25F, 10.0F, -4.5F, 5.0F, 11.0F, 7.0F, new Dilation(0.25F, 0.0F, 0.0F));
        ModelPartData leftArmData = bodyData.addChild("leftArm", leftArmBuilder, ModelTransform.pivot(11.0F, -16.0F, 0.0F));
        ModelPartBuilder rightArmBuilder = ModelPartBuilder.create();
        rightArmBuilder.uv(169, 0).cuboid(-5.0F, -1.0F, -3.5F, 6.0F, 12.0F, 7.0F);
        rightArmBuilder.uv(221, 0).cuboid(-4.75F, 10.0F, -4.0F, 5.0F, 11.0F, 7.0F, new Dilation(0.25F, 0.0F, 0.0F));
        ModelPartData rightArmData = bodyData.addChild("rightArm", rightArmBuilder, ModelTransform.pivot(-11.0F, -16.0F, 0.0F));
        ModelPartBuilder magmaBladeBuilder = ModelPartBuilder.create();
        magmaBladeBuilder.uv(39, 77).cuboid(-4.0F, -1.5F, -5.0F, 8.0F, 3.0F, 3.0F);
        magmaBladeBuilder.uv(0, 0).cuboid(-2.0F, -2.0F, -27.0F, 4.0F, 4.0F, 23.0F);
        ModelPartData magmaBladeData = rightArmData.addChild("magmaBlade", magmaBladeBuilder, ModelTransform.pivot(-2.5F, 19.0F, -3.0F));
        ModelPartBuilder leftLegBuilder = ModelPartBuilder.create();
        leftLegBuilder.uv(0, 47).cuboid(-3.0F, 0.0F, -3.5F, 6.0F, 8.0F, 7.0F);
        leftLegBuilder.uv(27, 47).cuboid(-2.25F, 8.0F, -4.5F, 5.0F, 7.0F, 8.0F, new Dilation(0.25F, 0.0F, 0.0F));
        ModelPartData leftLegData = rootData.addChild("leftLeg", leftLegBuilder, ModelTransform.pivot(5.0F, -15.0F, 0.0F));
        ModelPartBuilder rightLegBuilder = ModelPartBuilder.create();
        rightLegBuilder.uv(54, 47).cuboid(-3.0F, 0.0F, -3.5F, 6.0F, 8.0F, 7.0F);
        rightLegBuilder.uv(81, 47).cuboid(-2.75F, 8.0F, -4.5F, 5.0F, 7.0F, 8.0F, new Dilation(0.25F, 0.0F, 0.0F));
        ModelPartData rightLegData = rootData.addChild("rightLeg", rightLegBuilder, ModelTransform.pivot(-5.0F, -15.0F, 0.0F));
        ModelPartBuilder tail1Builder = ModelPartBuilder.create();
        tail1Builder.uv(129, 28).cuboid(-3.0F, -1.0F, 0.0F, 6.0F, 5.0F, 11.0F);
        tail1Builder.uv(156, 63).cuboid(-1.0F, -5.0F, 2.5F, 2.0F, 4.0F, 5.0F);
        ModelPartData tail1Data = bodyData.addChild("tail1", tail1Builder, ModelTransform.of(0.0F, -1.0F, 4.5F, 0.3142F, 0.0F, 0.0F));
        ModelPartBuilder tail2Builder = ModelPartBuilder.create();
        tail2Builder.uv(226, 28).cuboid(-2.0F, -2.0F, 0.0F, 4.0F, 4.0F, 11.0F);
        tail2Builder.uv(113, 63).cuboid(-3.5F, -2.5F, 10.0F, 7.0F, 5.0F, 5.0F);
        ModelPartData tail2Data = tail1Data.addChild("tail2", tail2Builder, ModelTransform.of(0.0F, 5.0F, 10.5F, -0.1745F, 0.0F, 0.0F));

        return TexturedModelData.of(modelData, 256, 256);
    }

    @Override
    public void setAngles(AetheriaEntityRenderState state) {
        super.setAngles(state);
        float t = state.ageInTicks;
        float swing = state.limbSwing;
        float speed = state.limbSwingAmount;
        float atk = state.handSwing;

        // Draconic Balrog flapping wings
        float flap = MathHelper.sin(t * 0.15F) * 0.34F + (speed * 0.18F);
        this.leftWing.yaw -= flap;
        this.rightWing.yaw += flap;
        this.leftWing.roll -= flap * 0.35F;
        this.rightWing.roll += flap * 0.35F;

        // Articulated serpentine tail sway
        this.tail1.yaw += MathHelper.sin(t * 0.12F) * 0.24F;
        this.tail2.yaw += MathHelper.sin(t * 0.12F - 1.0F) * 0.34F;
        this.tail2.pitch += MathHelper.cos(t * 0.10F) * 0.10F;

        // Roaring jaw pulse & head tracking
        this.jaw.pitch += 0.10F + Math.abs(MathHelper.sin(t * 0.11F)) * 0.18F;
        this.head.yaw += state.headYaw * ((float) Math.PI / 180.0F) * 0.65F;
        this.head.pitch += state.headPitch * ((float) Math.PI / 180.0F) * 0.50F;

        // Heavy demonic march
        this.leftLeg.pitch += MathHelper.cos(swing * 0.60F) * 0.52F * speed;
        this.rightLeg.pitch -= MathHelper.cos(swing * 0.60F) * 0.52F * speed;
        this.leftArm.pitch -= MathHelper.cos(swing * 0.60F) * 0.42F * speed;
        this.rightArm.pitch += MathHelper.cos(swing * 0.60F) * 0.35F * speed;

        // Magma greatsword cleave
        if (atk > 0.0F) {
            float cleave = MathHelper.sin(atk * (float) Math.PI);
            this.rightArm.pitch -= cleave * 2.05F;
            this.magmaBlade.pitch += cleave * 0.40F;
            this.jaw.pitch += cleave * 0.35F;
        } else if (state.attacking) {
            this.rightArm.pitch -= 0.40F;
            this.jaw.pitch += 0.25F;
        }
    }
}
