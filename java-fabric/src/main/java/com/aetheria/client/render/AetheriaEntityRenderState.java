package com.aetheria.client.render;

import net.minecraft.client.render.entity.state.LivingEntityRenderState;

/**
 * Shared render state for all 15 Aetheria RPG native 3D entity models (MC 1.21.4).
 */
public class AetheriaEntityRenderState extends LivingEntityRenderState {
    public float ageInTicks;
    public float limbSwing;
    public float limbSwingAmount;
    public boolean attacking;
    public float handSwing;
    public float headYaw;
    public float headPitch;
}
