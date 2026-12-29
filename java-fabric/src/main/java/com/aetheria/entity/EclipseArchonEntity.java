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
 * Arconte do Eclipse — Divindade Ophanim (820 HP, 36-cube celestial deity boss).
 * Special powers: Gravity Well & Eclipse Judgment.
 */
public class EclipseArchonEntity extends AetheriaBossEntity {
    public EclipseArchonEntity(EntityType<? extends HostileEntity> entityType, World world) {
        super(entityType, world, Text.literal("§bArconte do Eclipse §e— Divindade Ophanim"), BossBar.Color.BLUE);
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return HostileEntity.createHostileAttributes()
                .add(EntityAttributes.MAX_HEALTH, 820.0)
                .add(EntityAttributes.MOVEMENT_SPEED, 0.32)
                .add(EntityAttributes.ATTACK_DAMAGE, 19.0)
                .add(EntityAttributes.KNOCKBACK_RESISTANCE, 0.95)
                .add(EntityAttributes.ARMOR, 14.0)
                .add(EntityAttributes.FOLLOW_RANGE, 44.0);
    }

    @Override
    protected int beginTelegraphPower(ServerWorld world, int powerIndex, List<ServerPlayerEntity> nearby) {
        Vec3d pos = this.getPos();
        if (powerIndex == 0) {
            this.warnNearbyPlayers(nearby,
                    "§b⚠ [Arconte do Eclipse] §dPoço Gravitacional — Singularidade!",
                    "§d⚠ POÇO GRAVITACIONAL!");
            this.spawnParticleRing(world, pos, 13.0, 32, ParticleTypes.END_ROD, 1.5);
            this.playBossSound(world, SoundEvents.BLOCK_BEACON_AMBIENT, 1.3F, 0.70F);
            return 28;
        } else {
            this.markedPositions.clear();
            this.warnNearbyPlayers(nearby,
                    "§b⚠ [Arconte do Eclipse] §eJulgamento do Eclipse — Saia da marca!",
                    "§e⚠ JULGAMENTO DO ECLIPSE — MOVA-SE!");
            for (ServerPlayerEntity p : nearby) {
                Vec3d mark = p.getPos();
                this.markedPositions.add(mark);
                this.spawnParticleRing(world, mark, 3.8, 18, ParticleTypes.END_ROD, 0.3);
            }
            this.playBossSound(world, SoundEvents.ENTITY_LIGHTNING_BOLT_THUNDER, 1.2F, 1.15F);
            return 34;
        }
    }

    @Override
    protected void tickTelegraphVisuals(ServerWorld world, int powerIndex, int ticksRemaining) {
        if (powerIndex == 0 && ticksRemaining % 5 == 0) {
            Vec3d pos = this.getPos();
            double ringR = Math.max(2.5, (ticksRemaining / 28.0) * 12.0);
            this.spawnParticleRing(world, pos, ringR, 18, ParticleTypes.REVERSE_PORTAL, 1.2);
            // Continuous gravitational pull toward singularity core
            for (ServerPlayerEntity p : this.getNearbyPlayers(world, 13.5)) {
                Vec3d pull = pos.subtract(p.getPos());
                double len = Math.max(0.01, Math.hypot(pull.x, pull.z));
                p.addVelocity((pull.x / len) * 0.28, 0.04, (pull.z / len) * 0.28);
                p.velocityModified = true;
            }
        } else if (powerIndex == 1 && ticksRemaining % 6 == 0) {
            for (Vec3d mark : this.markedPositions) {
                this.spawnParticleRing(world, mark, 3.8, 12, ParticleTypes.ELECTRIC_SPARK, 0.25);
            }
        }
    }

    @Override
    protected void executeSpecialPower(ServerWorld world, int powerIndex) {
        Vec3d pos = this.getPos();
        if (powerIndex == 0) {
            // Singularity Outward Blast
            this.spawnParticleRing(world, pos, 9.5, 36, ParticleTypes.END_ROD, 1.3);
            world.spawnParticles(ParticleTypes.SONIC_BOOM, pos.x, pos.y + 1.5, pos.z, 1, 0.0, 0.0, 0.0, 0.0);
            this.playBossSound(world, SoundEvents.ENTITY_WARDEN_SONIC_BOOM, 1.3F, 0.90F);
            for (ServerPlayerEntity p : this.getNearbyPlayers(world, 10.0)) {
                p.damage(world, this.getDamageSources().magic(), 13.0F);
                this.applyRadialKnockback(p, pos, 1.65, 0.60);
                p.addStatusEffect(new StatusEffectInstance(StatusEffects.LEVITATION, 30, 0));
            }
        } else {
            // Eclipse Judgment Pillars
            this.playBossSound(world, SoundEvents.ENTITY_LIGHTNING_BOLT_IMPACT, 1.3F, 0.95F);
            List<ServerPlayerEntity> nearby = this.getNearbyPlayers(world, 26.0);
            for (Vec3d mark : this.markedPositions) {
                this.spawnParticlePillar(world, mark, 12.0, 16, ParticleTypes.END_ROD);
                this.spawnParticlePillar(world, mark, 10.0, 12, ParticleTypes.ELECTRIC_SPARK);
                this.spawnParticleRing(world, mark, 3.8, 22, ParticleTypes.SOUL_FIRE_FLAME, 0.4);
                for (ServerPlayerEntity p : nearby) {
                    if (p.getPos().squaredDistanceTo(mark) <= 3.8 * 3.8) {
                        p.damage(world, this.getDamageSources().magic(), 14.0F);
                        p.addStatusEffect(new StatusEffectInstance(StatusEffects.WITHER, 100, 1));
                    }
                }
            }
        }
    }

    @Override
    protected void dropBossLoot(ServerWorld world) {
        this.dropCustomItem(world, "celestial_blade", 1);
        this.dropCustomItem(world, "eclipse_sigil", 1);
        this.dropCustomItem(world, "adamantita_ingot", 8);
        this.dropCustomItem(world, "runestone_block", 12);
    }
}
