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
 * AetheriaRPG_RP/models/entity/eclipse_archon.geo.json (23 bones, 36 cubes, 128x128 box-UV atlas).
 */
public class EclipseArchonModel extends EntityModel<AetheriaEntityRenderState> {
    private final ModelPart root;
    private final ModelPart core;
    private final ModelPart crown;
    private final ModelPart wingTL;
    private final ModelPart wingTR;
    private final ModelPart wingBL;
    private final ModelPart wingBR;
    private final ModelPart haloOuter;
    private final ModelPart hOut0;
    private final ModelPart hOut1;
    private final ModelPart hOut2;
    private final ModelPart hOut3;
    private final ModelPart hOut4;
    private final ModelPart hOut5;
    private final ModelPart hOut6;
    private final ModelPart hOut7;
    private final ModelPart haloInner;
    private final ModelPart hIn0;
    private final ModelPart hIn1;
    private final ModelPart hIn2;
    private final ModelPart hIn3;
    private final ModelPart hIn4;
    private final ModelPart hIn5;

    public EclipseArchonModel(ModelPart root) {
        super(root);
        this.root = root.getChild("root");
        this.core = this.root.getChild("core");
        this.crown = this.core.getChild("crown");
        this.wingTL = this.core.getChild("wingTL");
        this.wingTR = this.core.getChild("wingTR");
        this.wingBL = this.core.getChild("wingBL");
        this.wingBR = this.core.getChild("wingBR");
        this.haloOuter = this.core.getChild("haloOuter");
        this.hOut0 = this.haloOuter.getChild("hOut0");
        this.hOut1 = this.haloOuter.getChild("hOut1");
        this.hOut2 = this.haloOuter.getChild("hOut2");
        this.hOut3 = this.haloOuter.getChild("hOut3");
        this.hOut4 = this.haloOuter.getChild("hOut4");
        this.hOut5 = this.haloOuter.getChild("hOut5");
        this.hOut6 = this.haloOuter.getChild("hOut6");
        this.hOut7 = this.haloOuter.getChild("hOut7");
        this.haloInner = this.core.getChild("haloInner");
        this.hIn0 = this.haloInner.getChild("hIn0");
        this.hIn1 = this.haloInner.getChild("hIn1");
        this.hIn2 = this.haloInner.getChild("hIn2");
        this.hIn3 = this.haloInner.getChild("hIn3");
        this.hIn4 = this.haloInner.getChild("hIn4");
        this.hIn5 = this.haloInner.getChild("hIn5");
    }

    public static TexturedModelData getTexturedModelData() {
        ModelData modelData = new ModelData();
        ModelPartData modelPartData = modelData.getRoot();

        ModelPartData rootData = modelPartData.addChild("root", ModelPartBuilder.create(), ModelTransform.pivot(0.0F, 24.0F, 0.0F));
        ModelPartBuilder coreBuilder = ModelPartBuilder.create();
        coreBuilder.uv(73, 0).cuboid(-5.0F, -5.0F, -5.0F, 10.0F, 10.0F, 10.0F);
        coreBuilder.uv(0, 0).cuboid(-9.0F, -1.0F, -9.0F, 18.0F, 2.0F, 18.0F);
        coreBuilder.uv(0, 21).cuboid(-7.0F, -7.0F, -1.0F, 14.0F, 14.0F, 2.0F);
        coreBuilder.uv(33, 78).cuboid(-3.0F, -3.0F, -5.75F, 6.0F, 6.0F, 1.0F, new Dilation(0.0F, 0.0F, 0.25F));
        coreBuilder.uv(48, 78).cuboid(-3.0F, -3.0F, 4.75F, 6.0F, 6.0F, 1.0F, new Dilation(0.0F, 0.0F, 0.25F));
        coreBuilder.uv(108, 54).cuboid(-2.5F, 8.0F, -2.5F, 5.0F, 7.0F, 5.0F);
        ModelPartData coreData = rootData.addChild("core", coreBuilder, ModelTransform.pivot(0.0F, -26.0F, 0.0F));
        ModelPartBuilder crownBuilder = ModelPartBuilder.create();
        crownBuilder.uv(0, 78).cuboid(-6.0F, -2.0F, -2.0F, 12.0F, 3.0F, 4.0F);
        crownBuilder.uv(17, 68).cuboid(5.0F, -7.0F, -1.5F, 3.0F, 6.0F, 3.0F);
        crownBuilder.uv(30, 68).cuboid(-8.0F, -7.0F, -1.5F, 3.0F, 6.0F, 3.0F);
        crownBuilder.uv(0, 68).cuboid(-2.0F, -9.0F, -2.0F, 4.0F, 5.0F, 4.0F);
        ModelPartData crownData = coreData.addChild("crown", crownBuilder, ModelTransform.pivot(0.0F, -13.0F, 0.0F));
        ModelPartBuilder wingTLBuilder = ModelPartBuilder.create();
        wingTLBuilder.uv(43, 68).cuboid(0.0F, -3.0F, -1.0F, 15.0F, 5.0F, 2.0F);
        wingTLBuilder.uv(0, 86).cuboid(6.0F, -7.25F, -0.25F, 17.0F, 4.0F, 1.0F, new Dilation(0.0F, 0.25F, 0.25F));
        wingTLBuilder.uv(35, 92).cuboid(2.0F, 2.0F, -0.25F, 13.0F, 4.0F, 1.0F, new Dilation(0.0F, 0.0F, 0.25F));
        ModelPartData wingTLData = coreData.addChild("wingTL", wingTLBuilder, ModelTransform.of(6.0F, -4.0F, 3.0F, 0.0F, -0.1745F, 0.5934F));
        ModelPartBuilder wingTRBuilder = ModelPartBuilder.create();
        wingTRBuilder.uv(78, 68).cuboid(-15.0F, -3.0F, -1.0F, 15.0F, 5.0F, 2.0F);
        wingTRBuilder.uv(37, 86).cuboid(-23.0F, -7.25F, -0.25F, 17.0F, 4.0F, 1.0F, new Dilation(0.0F, 0.25F, 0.25F));
        wingTRBuilder.uv(64, 92).cuboid(-15.0F, 2.0F, -0.25F, 13.0F, 4.0F, 1.0F, new Dilation(0.0F, 0.0F, 0.25F));
        ModelPartData wingTRData = coreData.addChild("wingTR", wingTRBuilder, ModelTransform.of(-6.0F, -4.0F, 3.0F, 0.0F, 0.1745F, -0.5934F));
        ModelPartBuilder wingBLBuilder = ModelPartBuilder.create();
        wingBLBuilder.uv(63, 78).cuboid(0.0F, -2.25F, -1.0F, 14.0F, 4.0F, 2.0F, new Dilation(0.0F, 0.25F, 0.0F));
        wingBLBuilder.uv(74, 86).cuboid(5.0F, 2.25F, -0.25F, 16.0F, 4.0F, 1.0F, new Dilation(0.0F, 0.25F, 0.25F));
        wingBLBuilder.uv(93, 92).cuboid(2.0F, -5.25F, -0.25F, 11.0F, 3.0F, 1.0F, new Dilation(0.0F, 0.25F, 0.25F));
        ModelPartData wingBLData = coreData.addChild("wingBL", wingBLBuilder, ModelTransform.of(6.0F, 4.0F, 3.0F, 0.0F, -0.1745F, -0.5934F));
        ModelPartBuilder wingBRBuilder = ModelPartBuilder.create();
        wingBRBuilder.uv(96, 78).cuboid(-14.0F, -2.25F, -1.0F, 14.0F, 4.0F, 2.0F, new Dilation(0.0F, 0.25F, 0.0F));
        wingBRBuilder.uv(0, 92).cuboid(-21.0F, 2.25F, -0.25F, 16.0F, 4.0F, 1.0F, new Dilation(0.0F, 0.25F, 0.25F));
        wingBRBuilder.uv(0, 98).cuboid(-13.0F, -5.25F, -0.25F, 11.0F, 3.0F, 1.0F, new Dilation(0.0F, 0.25F, 0.25F));
        ModelPartData wingBRData = coreData.addChild("wingBR", wingBRBuilder, ModelTransform.of(-6.0F, 4.0F, 3.0F, 0.0F, 0.1745F, 0.5934F));
        ModelPartData haloOuterData = coreData.addChild("haloOuter", ModelPartBuilder.create(), ModelTransform.pivot(0.0F, 0.0F, 0.0F));
        ModelPartBuilder hOut0Builder = ModelPartBuilder.create();
        hOut0Builder.uv(33, 21).cuboid(-2.0F, -5.5F, -2.0F, 4.0F, 11.0F, 4.0F);
        ModelPartData hOut0Data = haloOuterData.addChild("hOut0", hOut0Builder, ModelTransform.pivot(19.0F, 0.0F, 0.0F));
        ModelPartBuilder hOut1Builder = ModelPartBuilder.create();
        hOut1Builder.uv(50, 21).cuboid(-2.0F, -5.5F, -2.0F, 4.0F, 11.0F, 4.0F);
        ModelPartData hOut1Data = haloOuterData.addChild("hOut1", hOut1Builder, ModelTransform.of(13.44F, -13.44F, 0.0F, 0.0F, 0.0F, -0.7854F));
        ModelPartBuilder hOut2Builder = ModelPartBuilder.create();
        hOut2Builder.uv(67, 21).cuboid(-2.0F, -5.5F, -2.0F, 4.0F, 11.0F, 4.0F);
        ModelPartData hOut2Data = haloOuterData.addChild("hOut2", hOut2Builder, ModelTransform.of(0.0F, -19.0F, 0.0F, 0.0F, 0.0F, -1.5708F));
        ModelPartBuilder hOut3Builder = ModelPartBuilder.create();
        hOut3Builder.uv(84, 21).cuboid(-2.0F, -5.5F, -2.0F, 4.0F, 11.0F, 4.0F);
        ModelPartData hOut3Data = haloOuterData.addChild("hOut3", hOut3Builder, ModelTransform.of(-13.44F, -13.44F, 0.0F, 0.0F, 0.0F, -2.3562F));
        ModelPartBuilder hOut4Builder = ModelPartBuilder.create();
        hOut4Builder.uv(101, 21).cuboid(-2.0F, -5.5F, -2.0F, 4.0F, 11.0F, 4.0F);
        ModelPartData hOut4Data = haloOuterData.addChild("hOut4", hOut4Builder, ModelTransform.of(-19.0F, 0.0F, 0.0F, 0.0F, 0.0F, -3.1416F));
        ModelPartBuilder hOut5Builder = ModelPartBuilder.create();
        hOut5Builder.uv(0, 38).cuboid(-2.0F, -5.5F, -2.0F, 4.0F, 11.0F, 4.0F);
        ModelPartData hOut5Data = haloOuterData.addChild("hOut5", hOut5Builder, ModelTransform.of(-13.44F, 13.44F, 0.0F, 0.0F, 0.0F, -3.927F));
        ModelPartBuilder hOut6Builder = ModelPartBuilder.create();
        hOut6Builder.uv(17, 38).cuboid(-2.0F, -5.5F, -2.0F, 4.0F, 11.0F, 4.0F);
        ModelPartData hOut6Data = haloOuterData.addChild("hOut6", hOut6Builder, ModelTransform.of(0.0F, 19.0F, 0.0F, 0.0F, 0.0F, -4.7124F));
        ModelPartBuilder hOut7Builder = ModelPartBuilder.create();
        hOut7Builder.uv(34, 38).cuboid(-2.0F, -5.5F, -2.0F, 4.0F, 11.0F, 4.0F);
        ModelPartData hOut7Data = haloOuterData.addChild("hOut7", hOut7Builder, ModelTransform.of(13.44F, 13.44F, 0.0F, 0.0F, 0.0F, -5.4978F));
        ModelPartData haloInnerData = coreData.addChild("haloInner", ModelPartBuilder.create(), ModelTransform.of(0.0F, 0.0F, 0.0F, -0.4363F, 0.0F, -0.3142F));
        ModelPartBuilder hIn0Builder = ModelPartBuilder.create();
        hIn0Builder.uv(51, 38).cuboid(-2.0F, -2.0F, -4.5F, 4.0F, 4.0F, 9.0F);
        ModelPartData hIn0Data = haloInnerData.addChild("hIn0", hIn0Builder, ModelTransform.pivot(12.5F, 0.0F, 0.0F));
        ModelPartBuilder hIn1Builder = ModelPartBuilder.create();
        hIn1Builder.uv(78, 38).cuboid(-2.0F, -2.0F, -4.5F, 4.0F, 4.0F, 9.0F);
        ModelPartData hIn1Data = haloInnerData.addChild("hIn1", hIn1Builder, ModelTransform.of(6.25F, 0.0F, 10.83F, 0.0F, -1.0472F, 0.0F));
        ModelPartBuilder hIn2Builder = ModelPartBuilder.create();
        hIn2Builder.uv(0, 54).cuboid(-2.0F, -2.0F, -4.5F, 4.0F, 4.0F, 9.0F);
        ModelPartData hIn2Data = haloInnerData.addChild("hIn2", hIn2Builder, ModelTransform.of(-6.25F, 0.0F, 10.83F, 0.0F, -2.0944F, 0.0F));
        ModelPartBuilder hIn3Builder = ModelPartBuilder.create();
        hIn3Builder.uv(27, 54).cuboid(-2.0F, -2.0F, -4.5F, 4.0F, 4.0F, 9.0F);
        ModelPartData hIn3Data = haloInnerData.addChild("hIn3", hIn3Builder, ModelTransform.of(-12.5F, 0.0F, 0.0F, 0.0F, -3.1416F, 0.0F));
        ModelPartBuilder hIn4Builder = ModelPartBuilder.create();
        hIn4Builder.uv(54, 54).cuboid(-2.0F, -2.0F, -4.5F, 4.0F, 4.0F, 9.0F);
        ModelPartData hIn4Data = haloInnerData.addChild("hIn4", hIn4Builder, ModelTransform.of(-6.25F, 0.0F, -10.83F, 0.0F, -4.1888F, 0.0F));
        ModelPartBuilder hIn5Builder = ModelPartBuilder.create();
        hIn5Builder.uv(81, 54).cuboid(-2.0F, -2.0F, -4.5F, 4.0F, 4.0F, 9.0F);
        ModelPartData hIn5Data = haloInnerData.addChild("hIn5", hIn5Builder, ModelTransform.of(6.25F, 0.0F, -10.83F, 0.0F, -5.236F, 0.0F));

        return TexturedModelData.of(modelData, 128, 128);
    }

    @Override
    public void setAngles(AetheriaEntityRenderState state) {
        super.setAngles(state);
        float t = state.ageInTicks;
        float atk = state.handSwing;

        // Celestial floating hover
        this.core.pivotY += MathHelper.sin(t * 0.10F) * 2.2F;
        this.crown.pivotY += MathHelper.sin(t * 0.15F + 0.8F) * 1.1F;
        this.crown.yaw += MathHelper.sin(t * 0.06F) * 0.18F;

        // Counter-rotating Ophanim eye halos (outer vertical wheel + inner tilted gimbal)
        this.haloOuter.roll += t * 0.055F;
        this.haloInner.yaw -= t * 0.088F;
        this.haloInner.pitch += MathHelper.sin(t * 0.07F) * 0.20F;

        // 4 Seraphim X-wings beating in harmonic phase
        float flapTop = MathHelper.sin(t * 0.13F) * 0.30F;
        float flapBot = MathHelper.sin(t * 0.13F - 0.75F) * 0.26F;
        this.wingTL.yaw -= flapTop;
        this.wingTR.yaw += flapTop;
        this.wingTL.roll -= flapTop * 0.35F;
        this.wingTR.roll += flapTop * 0.35F;

        this.wingBL.yaw -= flapBot;
        this.wingBR.yaw += flapBot;
        this.wingBL.roll += flapBot * 0.30F;
        this.wingBR.roll -= flapBot * 0.30F;

        // Subtle gaze toward target
        this.core.yaw += state.headYaw * ((float) Math.PI / 180.0F) * 0.35F;

        // Judgment surge when attacking
        if (atk > 0.0F || state.attacking) {
            float surge = atk > 0.0F ? MathHelper.sin(atk * (float) Math.PI) : 0.45F;
            this.wingTL.yaw += surge * 0.45F;
            this.wingTR.yaw -= surge * 0.45F;
            this.haloOuter.roll += surge * 0.65F;
        }
    }
}
