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
 * AetheriaRPG_RP/models/entity/soul_reaper.geo.json (7 bones, 19 cubes, 128x128 box-UV atlas).
 */
public class SoulReaperModel extends EntityModel<AetheriaEntityRenderState> {
    private final ModelPart root;
    private final ModelPart body;
    private final ModelPart shroud;
    private final ModelPart head;
    private final ModelPart leftArm;
    private final ModelPart rightArm;
    private final ModelPart scythe;

    public SoulReaperModel(ModelPart root) {
        super(root);
        this.root = root.getChild("root");
        this.body = this.root.getChild("body");
        this.shroud = this.body.getChild("shroud");
        this.head = this.body.getChild("head");
        this.leftArm = this.body.getChild("leftArm");
        this.rightArm = this.body.getChild("rightArm");
        this.scythe = this.rightArm.getChild("scythe");
    }

    public static TexturedModelData getTexturedModelData() {
        ModelData modelData = new ModelData();
        ModelPartData modelPartData = modelData.getRoot();

        ModelPartData rootData = modelPartData.addChild("root", ModelPartBuilder.create(), ModelTransform.pivot(0.0F, 24.0F, 0.0F));
        ModelPartBuilder bodyBuilder = ModelPartBuilder.create();
        bodyBuilder.uv(5, 0).cuboid(-4.5F, -9.0F, -3.0F, 9.0F, 12.0F, 6.0F);
        bodyBuilder.uv(0, 43).cuboid(-6.5F, -9.25F, -3.5F, 13.0F, 3.0F, 7.0F, new Dilation(0.0F, 0.25F, 0.0F));
        ModelPartData bodyData = rootData.addChild("body", bodyBuilder, ModelTransform.pivot(0.0F, -16.0F, 0.0F));
        ModelPartBuilder shroudBuilder = ModelPartBuilder.create();
        shroudBuilder.uv(89, 28).cuboid(-4.0F, -0.5F, -2.5F, 8.0F, 6.0F, 5.0F);
        shroudBuilder.uv(62, 43).cuboid(-2.5F, 5.0F, -1.5F, 5.0F, 4.0F, 3.0F, new Dilation(0.0F, 0.0F, 0.3F));
        shroudBuilder.uv(117, 43).cuboid(-1.0F, 8.75F, -1.0F, 2.0F, 2.0F, 2.0F, new Dilation(0.2F, 0.25F, 0.0F));
        ModelPartData shroudData = bodyData.addChild("shroud", shroudBuilder, ModelTransform.pivot(0.0F, 3.0F, 0.0F));
        ModelPartBuilder headBuilder = ModelPartBuilder.create();
        headBuilder.uv(0, 28).cuboid(-3.5F, -7.0F, -3.5F, 7.0F, 7.0F, 7.0F);
        headBuilder.uv(52, 28).cuboid(-4.5F, -8.2F, -4.5F, 9.0F, 2.0F, 9.0F);
        headBuilder.uv(41, 43).cuboid(-4.5F, -6.75F, 3.6F, 9.0F, 7.0F, 1.0F, new Dilation(0.0F, 0.25F, 0.4F));
        headBuilder.uv(36, 0).cuboid(-4.25F, -6.75F, -4.0F, 1.0F, 7.0F, 8.0F, new Dilation(0.25F, 0.25F, 0.0F));
        headBuilder.uv(55, 0).cuboid(3.25F, -6.75F, -4.0F, 1.0F, 7.0F, 8.0F, new Dilation(0.25F, 0.25F, 0.0F));
        ModelPartData headData = bodyData.addChild("head", headBuilder, ModelTransform.pivot(0.0F, -9.0F, 0.0F));
        ModelPartBuilder leftArmBuilder = ModelPartBuilder.create();
        leftArmBuilder.uv(74, 0).cuboid(0.25F, -1.0F, -2.0F, 3.0F, 11.0F, 4.0F, new Dilation(0.25F, 0.0F, 0.0F));
        leftArmBuilder.uv(90, 43).cuboid(0.6F, 9.5F, -1.0F, 2.0F, 3.0F, 2.0F, new Dilation(0.1F, 0.0F, 0.2F));
        ModelPartData leftArmData = bodyData.addChild("leftArm", leftArmBuilder, ModelTransform.pivot(5.0F, -7.0F, 0.0F));
        ModelPartBuilder rightArmBuilder = ModelPartBuilder.create();
        rightArmBuilder.uv(89, 0).cuboid(-3.25F, -1.0F, -2.0F, 3.0F, 11.0F, 4.0F, new Dilation(0.25F, 0.0F, 0.0F));
        rightArmBuilder.uv(99, 43).cuboid(-2.7F, 9.5F, -1.0F, 2.0F, 3.0F, 2.0F, new Dilation(0.1F, 0.0F, 0.2F));
        ModelPartData rightArmData = bodyData.addChild("rightArm", rightArmBuilder, ModelTransform.pivot(-5.0F, -7.0F, 0.0F));
        ModelPartBuilder scytheBuilder = ModelPartBuilder.create();
        scytheBuilder.uv(0, 0).cuboid(-0.45F, -18.0F, -1.25F, 1.0F, 26.0F, 1.0F, new Dilation(0.25F, 0.0F, 0.25F));
        scytheBuilder.uv(0, 54).cuboid(-0.95F, -19.75F, -1.75F, 2.0F, 2.0F, 2.0F, new Dilation(0.25F));
        scytheBuilder.uv(29, 28).cuboid(-0.4F, -19.25F, -11.0F, 1.0F, 3.0F, 10.0F, new Dilation(0.0F, 0.25F, 0.0F));
        scytheBuilder.uv(79, 43).cuboid(-0.4F, -16.5F, -13.75F, 1.0F, 3.0F, 4.0F, new Dilation(0.0F, 0.0F, 0.25F));
        scytheBuilder.uv(108, 43).cuboid(-0.4F, -13.75F, -16.0F, 1.0F, 2.0F, 3.0F, new Dilation(0.0F, 0.25F, 0.0F));
        ModelPartData scytheData = rightArmData.addChild("scythe", scytheBuilder, ModelTransform.pivot(-1.8F, 11.0F, -1.0F));

        return TexturedModelData.of(modelData, 128, 128);
    }

    @Override
    public void setAngles(AetheriaEntityRenderState state) {
        super.setAngles(state);
        float t = state.ageInTicks;
        float atk = state.handSwing;

        // Spectral hovering & gliding sway
        this.body.pivotY += MathHelper.sin(t * 0.13F) * 1.8F;
        this.body.pitch += MathHelper.sin(t * 0.09F) * 0.07F;
        this.shroud.pitch += 0.10F + MathHelper.sin(t * 0.13F - 0.6F) * 0.12F;
        this.shroud.roll += MathHelper.cos(t * 0.10F) * 0.08F;

        // Reaping scythe posture
        this.rightArm.pitch -= 0.30F + MathHelper.sin(t * 0.12F) * 0.10F;
        this.leftArm.pitch -= 0.25F + MathHelper.cos(t * 0.12F) * 0.12F;
        this.head.yaw += state.headYaw * ((float) Math.PI / 180.0F) * 0.75F;
        this.head.pitch += state.headPitch * ((float) Math.PI / 180.0F) * 0.55F;

        if (atk > 0.0F) {
            float slash = MathHelper.sin(atk * (float) Math.PI);
            this.rightArm.pitch -= slash * 1.85F;
            this.rightArm.yaw -= slash * 0.45F;
            this.scythe.pitch += slash * 0.55F;
        } else if (state.attacking) {
            this.rightArm.pitch -= 0.55F;
        }
    }
}
