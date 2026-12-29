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
 * AetheriaRPG_RP/models/entity/void_wraith.geo.json (10 bones, 15 cubes, 128x128 box-UV atlas).
 */
public class VoidWraithModel extends EntityModel<AetheriaEntityRenderState> {
    private final ModelPart root;
    private final ModelPart body;
    private final ModelPart head;
    private final ModelPart hat;
    private final ModelPart rightArm;
    private final ModelPart leftArm;
    private final ModelPart rightLeg;
    private final ModelPart leftLeg;
    private final ModelPart rightItem;
    private final ModelPart leftItem;

    public VoidWraithModel(ModelPart root) {
        super(root);
        this.root = root.getChild("root");
        this.body = this.root.getChild("body");
        this.head = this.body.getChild("head");
        this.hat = this.head.getChild("hat");
        this.rightArm = this.body.getChild("rightArm");
        this.leftArm = this.body.getChild("leftArm");
        this.rightLeg = this.root.getChild("rightLeg");
        this.leftLeg = this.root.getChild("leftLeg");
        this.rightItem = this.rightArm.getChild("rightItem");
        this.leftItem = this.leftArm.getChild("leftItem");
    }

    public static TexturedModelData getTexturedModelData() {
        ModelData modelData = new ModelData();
        ModelPartData modelPartData = modelData.getRoot();

        ModelPartData rootData = modelPartData.addChild("root", ModelPartBuilder.create(), ModelTransform.pivot(0.0F, 24.0F, 0.0F));
        ModelPartBuilder bodyBuilder = ModelPartBuilder.create();
        bodyBuilder.uv(19, 0).cuboid(-4.0F, -12.0F, -2.5F, 8.0F, 12.0F, 5.0F);
        bodyBuilder.uv(30, 39).cuboid(-6.0F, -16.0F, -1.0F, 2.0F, 5.0F, 2.0F);
        bodyBuilder.uv(39, 39).cuboid(4.0F, -16.0F, -1.0F, 2.0F, 5.0F, 2.0F);
        bodyBuilder.uv(21, 39).cuboid(-1.0F, -9.0F, 2.5F, 2.0F, 6.0F, 2.0F);
        bodyBuilder.uv(53, 22).cuboid(-4.0F, -0.6F, -2.5F, 8.0F, 8.0F, 5.0F, new Dilation(0.4F));
        bodyBuilder.uv(0, 0).cuboid(-4.0F, -11.0F, 2.6F, 8.0F, 20.0F, 1.0F);
        ModelPartData bodyData = rootData.addChild("body", bodyBuilder, ModelTransform.pivot(0.0F, -12.0F, 0.0F));
        ModelPartBuilder headBuilder = ModelPartBuilder.create();
        headBuilder.uv(46, 0).cuboid(-4.0F, -8.0F, -4.0F, 8.0F, 8.0F, 8.0F);
        ModelPartData headData = bodyData.addChild("head", headBuilder, ModelTransform.pivot(0.0F, -12.0F, 0.0F));
        ModelPartBuilder hatBuilder = ModelPartBuilder.create();
        hatBuilder.uv(80, 22).cuboid(-4.5F, -9.0F, -4.5F, 9.0F, 2.0F, 9.0F);
        hatBuilder.uv(0, 39).cuboid(-4.5F, -8.0F, 3.75F, 9.0F, 8.0F, 1.0F, new Dilation(0.0F, 0.0F, 0.25F));
        hatBuilder.uv(15, 22).cuboid(-4.5F, -7.0F, -4.0F, 1.0F, 7.0F, 8.0F);
        hatBuilder.uv(34, 22).cuboid(3.5F, -7.0F, -4.0F, 1.0F, 7.0F, 8.0F);
        ModelPartData hatData = headData.addChild("hat", hatBuilder, ModelTransform.pivot(0.0F, 0.0F, 0.0F));
        ModelPartBuilder rightArmBuilder = ModelPartBuilder.create();
        rightArmBuilder.uv(79, 0).cuboid(-3.0F, -2.0F, -2.0F, 3.0F, 12.0F, 4.0F);
        ModelPartData rightArmData = bodyData.addChild("rightArm", rightArmBuilder, ModelTransform.pivot(-4.0F, -10.0F, 0.0F));
        ModelPartBuilder leftArmBuilder = ModelPartBuilder.create();
        leftArmBuilder.uv(94, 0).cuboid(0.0F, -2.0F, -2.0F, 3.0F, 12.0F, 4.0F);
        ModelPartData leftArmData = bodyData.addChild("leftArm", leftArmBuilder, ModelTransform.pivot(4.0F, -10.0F, 0.0F));
        ModelPartBuilder rightLegBuilder = ModelPartBuilder.create();
        rightLegBuilder.uv(109, 0).cuboid(-1.5F, 0.0F, -2.0F, 3.0F, 12.0F, 4.0F);
        ModelPartData rightLegData = rootData.addChild("rightLeg", rightLegBuilder, ModelTransform.pivot(-1.5F, -12.0F, 0.0F));
        ModelPartBuilder leftLegBuilder = ModelPartBuilder.create();
        leftLegBuilder.uv(0, 22).cuboid(-1.5F, 0.0F, -2.0F, 3.0F, 12.0F, 4.0F);
        ModelPartData leftLegData = rootData.addChild("leftLeg", leftLegBuilder, ModelTransform.pivot(1.5F, -12.0F, 0.0F));
        ModelPartData rightItemData = rightArmData.addChild("rightItem", ModelPartBuilder.create(), ModelTransform.pivot(-1.5F, 9.0F, 0.0F));
        ModelPartData leftItemData = leftArmData.addChild("leftItem", ModelPartBuilder.create(), ModelTransform.pivot(1.5F, 9.0F, 0.0F));

        return TexturedModelData.of(modelData, 128, 128);
    }

    @Override
    public void setAngles(AetheriaEntityRenderState state) {
        super.setAngles(state);
        float t = state.ageInTicks;
        float swing = state.limbSwing;
        float speed = state.limbSwingAmount;
        float atk = state.handSwing;

        // Eerie floating wraith motion (move whole root so legs stay joined to torso)
        this.root.pivotY += MathHelper.sin(t * 0.14F) * 1.2F - 1.2F;
        this.head.yaw += state.headYaw * ((float) Math.PI / 180.0F) * 0.80F;
        this.head.pitch += state.headPitch * ((float) Math.PI / 180.0F) * 0.60F;
        this.rightLeg.pitch += MathHelper.cos(swing * 0.6662F) * 0.45F * speed + 0.15F;
        this.leftLeg.pitch -= MathHelper.cos(swing * 0.6662F) * 0.45F * speed - 0.15F;
        this.rightArm.pitch -= 0.55F + MathHelper.sin(t * 0.15F) * 0.15F;
        this.leftArm.pitch -= 0.55F - MathHelper.sin(t * 0.15F) * 0.15F;
        if (atk > 0.0F) {
            float slash = MathHelper.sin(atk * (float) Math.PI);
            this.rightArm.pitch -= slash * 1.35F;
            this.leftArm.pitch -= slash * 1.15F;
        }
    }
}
