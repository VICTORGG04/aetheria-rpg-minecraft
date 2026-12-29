package com.aetheria.entity;

import java.util.List;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.boss.BossBar;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;

/**
 * Ignaroth, Senhor de Umbra Pyra (650 HP, 37-cube draconic Balrog boss).
 * Special powers: Magma Nova & Ash Pull / Meteor Volley.
 */
public class IgnisOverlordEntity extends AetheriaBossEntity {
    public IgnisOverlordEntity(EntityType<? extends HostileEntity> entityType, World world) {
        super(entityType, world, Text.literal("§cIgnaroth §6— Senhor de Umbra Pyra"), BossBar.Color.RED);
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return HostileEntity.createHostileAttributes()
                .add(EntityAttributes.MAX_HEALTH, 650.0)
                .add(EntityAttributes.MOVEMENT_SPEED, 0.26)
                .add(EntityAttributes.ATTACK_DAMAGE, 17.0)
                .add(EntityAttributes.KNOCKBACK_RESISTANCE, 0.92)
                .add(EntityAttributes.ARMOR, 12.0)
                .add(EntityAttributes.FOLLOW_RANGE, 40.0);
    }

    @Override
    protected int beginTelegraphPower(ServerWorld world, int powerIndex, List<ServerPlayerEntity> nearby) {
        Vec3d pos = this.getPos();
        if (powerIndex == 0) {
            this.warnNearbyPlayers(nearby,
                    "§c⚠ [Ignaroth] §6Carregando Nova de Magma!",
                    "§c⚠ NOVA DE MAGMA — RECUE!");
            this.spawnParticleRing(world, pos, 11.0, 32, ParticleTypes.FLAME, 0.7);
            this.playBossSound(world, SoundEvents.ENTITY_BLAZE_SHOOT, 1.3F, 0.65F);
            return 30;
        } else {
            this.markedPositions.clear();
            this.warnNearbyPlayers(nearby,
                    "§c⚠ [Ignaroth] §ePuxão das Cinzas & Chuva de Meteoros!",
                    "§6⚠ CHUVA DE METEOROS — MOVA-SE!");
            for (ServerPlayerEntity p : nearby) {
                this.markedPositions.add(p.getPos());
                this.spawnParticleRing(world, p.getPos(), 2.8, 14, ParticleTypes.LAVA, 0.6);
                // Ash pull slightly toward boss
                Vec3d pull = pos.subtract(p.getPos());
                double len = Math.max(0.01, Math.hypot(pull.x, pull.z));
                p.addVelocity((pull.x / len) * 0.55, 0.20, (pull.z / len) * 0.55);
                p.velocityModified = true;
            }
            this.playBossSound(world, SoundEvents.ENTITY_GHAST_WARN, 1.3F, 0.75F);
            return 30;
        }
    }

    @Override
    protected void tickTelegraphVisuals(ServerWorld world, int powerIndex, int ticksRemaining) {
        if (ticksRemaining % 6 == 0) {
            if (powerIndex == 0) {
                this.spawnParticleRing(world, this.getPos(), 11.0, 18, ParticleTypes.FLAME, 0.6);
            } else {
                for (Vec3d mark : this.markedPositions) {
                    this.spawnParticleRing(world, mark, 2.8, 10, ParticleTypes.FLAME, 0.3);
                }
            }
        }
    }

    @Override
    protected void executeSpecialPower(ServerWorld world, int powerIndex) {
        Vec3d pos = this.getPos();
        if (powerIndex == 0) {
            // Magma Nova
            this.spawnParticleRing(world, pos, 6.0, 22, ParticleTypes.LAVA, 0.8);
            this.spawnParticleRing(world, pos, 11.5, 36, ParticleTypes.FLAME, 0.8);
            world.spawnParticles(ParticleTypes.EXPLOSION_EMITTER, pos.x, pos.y + 1.0, pos.z, 2, 1.0, 0.5, 1.0, 0.0);
            this.playBossSound(world, SoundEvents.ENTITY_DRAGON_FIREBALL_EXPLODE, 1.4F, 0.70F);
            for (ServerPlayerEntity p : this.getNearbyPlayers(world, 12.0)) {
                p.damage(world, this.getDamageSources().onFire(), 12.0F);
                p.setOnFireFor(6.0F);
                this.applyRadialKnockback(p, pos, 1.35, 0.50);
            }
        } else {
            // Meteor Volley
            this.playBossSound(world, SoundEvents.ENTITY_WITHER_BREAK_BLOCK, 1.3F, 0.80F);
            List<ServerPlayerEntity> nearby = this.getNearbyPlayers(world, 24.0);
            for (Vec3d mark : this.markedPositions) {
                this.spawnParticlePillar(world, mark, 8.0, 10, ParticleTypes.FLAME);
                world.spawnParticles(ParticleTypes.EXPLOSION, mark.x, mark.y + 0.5, mark.z, 4, 1.2, 0.4, 1.2, 0.05);
                world.spawnParticles(ParticleTypes.LAVA, mark.x, mark.y + 0.6, mark.z, 12, 1.4, 0.5, 1.4, 0.1);
                for (ServerPlayerEntity p : nearby) {
                    if (p.getPos().squaredDistanceTo(mark) <= 3.6 * 3.6) {
                        p.damage(world, this.getDamageSources().onFire(), 10.0F);
                        p.setOnFireFor(4.0F);
                        this.applyRadialKnockback(p, mark, 0.90, 0.40);
                    }
                }
            }
        }
    }

    @Override
    protected void dropBossLoot(ServerWorld world) {
        this.dropCustomItem(world, "ignis_greatsword", 1);
        this.dropCustomItem(world, "ignis_ingot", 8);
        this.dropCustomItem(world, "ignis_shard", 10);
        this.dropCustomItem(world, "adamantita_ingot", 4);
    }
}
