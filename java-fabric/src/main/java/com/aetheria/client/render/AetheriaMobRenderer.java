package com.aetheria.client.render;

import net.minecraft.client.render.entity.EntityRendererFactory;
import net.minecraft.client.render.entity.MobEntityRenderer;
import net.minecraft.client.render.entity.model.EntityModel;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.MathHelper;

/**
 * Native Minecraft 1.21.4 MobEntityRenderer for Aetheria RPG entities and bosses.
 */
public class AetheriaMobRenderer<T extends MobEntity, M extends EntityModel<AetheriaEntityRenderState>>
        extends MobEntityRenderer<T, AetheriaEntityRenderState, M> {

    private final Identifier texture;

    public AetheriaMobRenderer(EntityRendererFactory.Context context, M model, float shadowRadius, Identifier texture) {
        super(context, model, shadowRadius);
        this.texture = texture;
    }

    @Override
    public AetheriaEntityRenderState createRenderState() {
        return new AetheriaEntityRenderState();
    }

    @Override
    public void updateRenderState(T entity, AetheriaEntityRenderState state, float tickDelta) {
        super.updateRenderState(entity, state, tickDelta);
        state.ageInTicks = entity.age + tickDelta;
        state.limbSwing = entity.limbAnimator.getPos(tickDelta);
        state.limbSwingAmount = entity.limbAnimator.getSpeed(tickDelta);
        state.attacking = entity.isAttacking() || entity.handSwinging;
        state.handSwing = entity.getHandSwingProgress(tickDelta);
        float bodyYaw = MathHelper.lerpAngleDegrees(tickDelta, entity.prevBodyYaw, entity.bodyYaw);
        float headYaw = MathHelper.lerpAngleDegrees(tickDelta, entity.prevHeadYaw, entity.headYaw);
        state.headYaw = MathHelper.wrapDegrees(headYaw - bodyYaw);
        state.headPitch = MathHelper.lerp(tickDelta, entity.prevPitch, entity.getPitch());
    }

    @Override
    public Identifier getTexture(AetheriaEntityRenderState state) {
        return this.texture;
    }
}
