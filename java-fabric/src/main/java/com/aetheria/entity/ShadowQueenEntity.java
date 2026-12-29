package com.aetheria.entity;

import java.util.List;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.boss.BossBar;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;

/**
 * Rainha Sombria — Soberana do Vórtice (580 HP, 34-cube legless phantom boss).
 * Special powers: Void Blink & Phantom Blade Fan.
 */
public class ShadowQueenEntity extends AetheriaBossEntity {
    public ShadowQueenEntity(EntityType<? extends HostileEntity> entityType, World world) {
        super(entityType, world, Text.literal("§5Rainha Sombria §d— Soberana do Vórtice"), BossBar.Color.PURPLE);
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return HostileEntity.createHostileAttributes()
                .add(EntityAttributes.MAX_HEALTH, 580.0)
                .add(EntityAttributes.MOVEMENT_SPEED, 0.30)
                .add(EntityAttributes.ATTACK_DAMAGE, 16.0)
                .add(EntityAttributes.KNOCKBACK_RESISTANCE, 0.88)
                .add(EntityAttributes.ARMOR, 8.0)
                .add(EntityAttributes.FOLLOW_RANGE, 40.0);
    }

    @Override
    protected int beginTelegraphPower(ServerWorld world, int powerIndex, List<ServerPlayerEntity> nearby) {
        Vec3d pos = this.getPos();
        ServerPlayerEntity target = nearby.get(0);
        if (powerIndex == 0) {
            this.markedPositions.clear();
            // Mark spot slightly behind target
            Vec3d look = target.getRotationVec(1.0F);
            Vec3d blinkDest = target.getPos().subtract(look.x * 2.2, 0.0, look.z * 2.2);
            this.markedPositions.add(blinkDest);
            this.warnNearbyPlayers(nearby,
                    "§5⚠ [Rainha Sombria] §dDesaparece no Vórtice...",
                    "§5⚠ SALTO DO VAZIO!");
            this.spawnParticleRing(world, pos, 3.0, 18, ParticleTypes.DRAGON_BREATH, 1.0);
            this.spawnParticleRing(world, target.getPos(), 2.6, 16, ParticleTypes.PORTAL, 0.7);
            this.playBossSound(world, SoundEvents.ENTITY_ENDERMAN_TELEPORT, 1.2F, 0.80F);
            return 24;
        } else {
            this.aimedAngle = Math.atan2(target.getZ() - pos.z, target.getX() - pos.x);
            this.warnNearbyPlayers(nearby,
                    "§5⚠ [Rainha Sombria] §dAbre o Leque de Lâminas Espectrais!",
                    "§d⚠ LEQUE DE LÂMINAS — DESVIE!");
            for (int k = -2; k <= 2; k++) {
                double a = this.aimedAngle + k * 0.24;
                for (int r = 2; r <= 10; r += 2) {
                    world.spawnParticles(ParticleTypes.END_ROD,
                            pos.x + Math.cos(a) * r, pos.y + 1.4, pos.z + Math.sin(a) * r,
                            1, 0.05, 0.05, 0.05, 0.01);
                }
            }
            this.playBossSound(world, SoundEvents.ENTITY_VEX_CHARGE, 1.2F, 0.90F);
            return 28;
        }
    }

    @Override
    protected void executeSpecialPower(ServerWorld world, int powerIndex) {
        if (powerIndex == 0) {
            // Void Blink
            Vec3d dest = this.markedPositions.isEmpty() ? this.getPos() : this.markedPositions.get(0);
            this.requestTeleport(dest.x, dest.y, dest.z);
            this.spawnParticleRing(world, dest, 3.5, 24, ParticleTypes.DRAGON_BREATH, 1.0);
            this.playBossSound(world, SoundEvents.ENTITY_ENDERMAN_TELEPORT, 1.3F, 0.65F);
            for (ServerPlayerEntity p : this.getNearbyPlayers(world, 5.2)) {
                p.damage(world, this.getDamageSources().magic(), 10.0F);
                p.addStatusEffect(new StatusEffectInstance(StatusEffects.BLINDNESS, 70, 0));
                p.addStatusEffect(new StatusEffectInstance(StatusEffects.WITHER, 80, 1));
            }
        } else {
            // Phantom Blade Fan
            Vec3d pos = this.getPos();
            this.playBossSound(world, SoundEvents.ENTITY_WITHER_SHOOT, 1.2F, 1.20F);
            for (int k = -2; k <= 2; k++) {
                double a = this.aimedAngle + k * 0.24;
                for (int r = 2; r <= 11; r += 2) {
                    world.spawnParticles(ParticleTypes.SWEEP_ATTACK,
                            pos.x + Math.cos(a) * r, pos.y + 1.3, pos.z + Math.sin(a) * r,
                            1, 0.1, 0.1, 0.1, 0.0);
                    world.spawnParticles(ParticleTypes.WITCH,
                            pos.x + Math.cos(a) * r, pos.y + 1.3, pos.z + Math.sin(a) * r,
                            3, 0.2, 0.2, 0.2, 0.03);
                }
            }
            for (ServerPlayerEntity p : this.getNearbyPlayers(world, 11.5)) {
                double pAngle = Math.atan2(p.getZ() - pos.z, p.getX() - pos.x);
                double diff = Math.abs(Math.atan2(Math.sin(pAngle - this.aimedAngle), Math.cos(pAngle - this.aimedAngle)));
                if (diff <= 0.65) {
                    p.damage(world, this.getDamageSources().magic(), 12.0F);
                    p.addStatusEffect(new StatusEffectInstance(StatusEffects.DARKNESS, 80, 0));
                    this.applyRadialKnockback(p, pos, 1.15, 0.35);
                }
            }
        }
    }

    @Override
    protected void dropBossLoot(ServerWorld world) {
        this.dropCustomItem(world, "runeblade", 1);
        this.dropCustomItem(world, "aether_wings_chestplate", 1);
        this.dropCustomItem(world, "mithril_ingot", 6);
        this.dropCustomItem(world, "aether_essence", 8);
    }
}
