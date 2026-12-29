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
 * AetheriaRPG_RP/models/entity/npc_merchant.geo.json (10 bones, 10 cubes, 64x64 box-UV atlas).
 */
public class NpcMerchantModel extends EntityModel<AetheriaEntityRenderState> {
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

    public NpcMerchantModel(ModelPart root) {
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
        bodyBuilder.uv(0, 0).cuboid(-4.0F, -12.0F, -2.5F, 8.0F, 12.0F, 5.0F);
        bodyBuilder.uv(0, 35).cuboid(-4.0F, -0.6F, -2.5F, 8.0F, 8.0F, 5.0F, new Dilation(0.4F));
        bodyBuilder.uv(27, 35).cuboid(-3.0F, -11.0F, 2.5F, 6.0F, 9.0F, 3.0F);
        ModelPartData bodyData = rootData.addChild("body", bodyBuilder, ModelTransform.pivot(0.0F, -12.0F, 0.0F));
        ModelPartBuilder headBuilder = ModelPartBuilder.create();
        headBuilder.uv(27, 0).cuboid(-4.0F, -8.0F, -4.0F, 8.0F, 8.0F, 8.0F);
        ModelPartData headData = bodyData.addChild("head", headBuilder, ModelTransform.pivot(0.0F, -12.0F, 0.0F));
        ModelPartBuilder hatBuilder = ModelPartBuilder.create();
        hatBuilder.uv(0, 49).cuboid(-4.0F, -8.25F, -4.0F, 8.0F, 2.0F, 8.0F, new Dilation(0.3F, 0.25F, 0.3F));
        hatBuilder.uv(33, 49).cuboid(-4.0F, -6.0F, 3.2F, 8.0F, 5.0F, 1.0F, new Dilation(0.3F, 0.0F, 0.2F));
        ModelPartData hatData = headData.addChild("hat", hatBuilder, ModelTransform.pivot(0.0F, 0.0F, 0.0F));
        ModelPartBuilder rightArmBuilder = ModelPartBuilder.create();
        rightArmBuilder.uv(34, 18).cuboid(-3.0F, -2.0F, -2.0F, 3.0F, 12.0F, 4.0F);
        ModelPartData rightArmData = bodyData.addChild("rightArm", rightArmBuilder, ModelTransform.pivot(-4.0F, -10.0F, 0.0F));
        ModelPartBuilder leftArmBuilder = ModelPartBuilder.create();
        leftArmBuilder.uv(49, 18).cuboid(0.0F, -2.0F, -2.0F, 3.0F, 12.0F, 4.0F);
        ModelPartData leftArmData = bodyData.addChild("leftArm", leftArmBuilder, ModelTransform.pivot(4.0F, -10.0F, 0.0F));
        ModelPartBuilder rightLegBuilder = ModelPartBuilder.create();
        rightLegBuilder.uv(0, 18).cuboid(-2.0F, 0.0F, -2.0F, 4.0F, 12.0F, 4.0F);
        ModelPartData rightLegData = rootData.addChild("rightLeg", rightLegBuilder, ModelTransform.pivot(-2.0F, -12.0F, 0.0F));
        ModelPartBuilder leftLegBuilder = ModelPartBuilder.create();
        leftLegBuilder.uv(17, 18).cuboid(-2.0F, 0.0F, -2.0F, 4.0F, 12.0F, 4.0F);
        ModelPartData leftLegData = rootData.addChild("leftLeg", leftLegBuilder, ModelTransform.pivot(2.0F, -12.0F, 0.0F));
        ModelPartData rightItemData = rightArmData.addChild("rightItem", ModelPartBuilder.create(), ModelTransform.pivot(-1.5F, 9.0F, 0.0F));
        ModelPartData leftItemData = leftArmData.addChild("leftItem", ModelPartBuilder.create(), ModelTransform.pivot(1.5F, 9.0F, 0.0F));

        return TexturedModelData.of(modelData, 64, 64);
    }

    @Override
    public void setAngles(AetheriaEntityRenderState state) {
        super.setAngles(state);
        float t = state.ageInTicks;
        float swing = state.limbSwing;
        float speed = state.limbSwingAmount;

        this.head.yaw += state.headYaw * ((float) Math.PI / 180.0F) * 0.85F;
        this.head.pitch += state.headPitch * ((float) Math.PI / 180.0F) * 0.65F;
        this.rightLeg.pitch += MathHelper.cos(swing * 0.6662F) * 0.90F * speed;
        this.leftLeg.pitch -= MathHelper.cos(swing * 0.6662F) * 0.90F * speed;
        this.rightArm.pitch -= MathHelper.cos(swing * 0.6662F) * 0.65F * speed;
        this.leftArm.pitch += MathHelper.cos(swing * 0.6662F) * 0.65F * speed;
        this.rightArm.roll += MathHelper.sin(t * 0.067F) * 0.04F;
        this.leftArm.roll -= MathHelper.sin(t * 0.067F) * 0.04F;
    }
}
